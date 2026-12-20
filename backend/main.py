import pandas as pd
from fastapi import HTTPException

from backend.pdf_processing.extract_text import extract_pdf_text
from backend.pdf_processing.extract_parameters import extract_cbc_parameters
from backend.parameter_matching.matching_engine import match_parameter
from backend.parameter_matching.exact_matching import load_alias_dictionary
from backend.parameter_matching.unit_matching import load_unit_dictionary
from backend.reference_classification.classification_engine import classify_report_results
from backend.rag.retriever import retrieve_information
from backend.llm.llm_explainer import generate_batch_explanations
from backend.observability.langfuse_tracing import trace_step

def build_educational_context(parameter_name):
    query = f"What is {parameter_name} and what does it measure or do?"
    try:
        chunks = retrieve_information(query, top_k=2)
    except Exception:
        return {
            "status": "unavailable",
            "items": [],
            "chunks": [],
            "message": "Educational retrieval is unavailable. Check that the RAG knowledge base is built."
        }

    if not chunks:
        return {
            "status": "not_found",
            "items": [],
            "chunks": [],
            "message": "No relevant educational information was found."
        }

    return {
        "status": "retrieved",
        "items": [
            {"content": chunk["content"], "source": chunk["source"]}
            for chunk in chunks
        ],
        "chunks": chunks,
        "message": "Retrieved educational context only; it is not a diagnosis."
    }



def analyze_report(pdf_path, age, sex, lab_name, filename):
    with trace_step("labwise_pdf_text_extraction", metadata={"file_type": "pdf"}):
        extracted_text = extract_pdf_text(pdf_path)
    if not extracted_text.strip():
        raise HTTPException(
            status_code=422,
            detail="No selectable text was found. Scanned PDFs need OCR support, which is not enabled yet."
        )

    with trace_step("labwise_cbc_parameter_extraction"):
        extracted_df = extract_cbc_parameters(extracted_text)
    if extracted_df.empty:
        raise HTTPException(
            status_code=422,
            detail="No CBC parameters were recognized in this PDF layout."
        )

    alias_df = load_alias_dictionary()
    unit_df = load_unit_dictionary()
    matching_results = [
        match_parameter(row["Parameter"], row["Unit"], alias_df, unit_df)
        for _, row in extracted_df.iterrows()
    ]

    combined_df = pd.concat(
        [extracted_df.reset_index(drop=True), pd.DataFrame(matching_results)],
        axis=1
    )

    report_results = []
    accepted_indices = []
    for index, row in combined_df.iterrows():
        if row["Final_Status"] == "Accepted":
            report_results.append({
                "Standard_Name": row["Standard_Name"],
                "Value": row["Value"],
                "Unit": row["Unit"]
            })
            accepted_indices.append(index)

    if report_results:
        with trace_step("labwise_reference_classification", metadata={"parameter_count": len(report_results)}):
            classified = classify_report_results(
                report_results,
                sex=sex,
                age=age,
                lab_name=lab_name.strip() or None
            )
        classification_df = pd.DataFrame(classified, index=accepted_indices)
        for column in [
            "Lower_Limit", "Upper_Limit", "Reference_Source",
            "Reference_ID", "Selection_Status", "Classification"
        ]:
            combined_df[column] = None
            if column in classification_df.columns:
                combined_df.loc[classification_df.index, column] = classification_df[column]
    else:
        for column in [
            "Lower_Limit", "Upper_Limit", "Reference_Source",
            "Reference_ID", "Selection_Status", "Classification"
        ]:
            combined_df[column] = None

    combined_df = combined_df.astype(object).where(pd.notna(combined_df), None)
    results = []
    batch_items = []
    result_indexes = []

    for row in combined_df.to_dict(orient="records"):
        row["explanation"] = {
            "status": "not_available",
            "text": None,
            "message": "An explanation is not available for this parameter."
        }

        if row.get("Final_Status") == "Accepted" and row.get("Standard_Name"):
            educational = build_educational_context(row["Standard_Name"])
            chunks = educational.pop("chunks")
            row["educational_context"] = educational

            classification = row.get("Classification")
            if chunks and classification in ["Low", "Normal", "High"]:
                lower = row.get("Lower_Limit")
                upper = row.get("Upper_Limit")
                reference_range = (
                    f"{lower} - {upper} {row.get('Unit') or ''}".strip()
                    if lower is not None and upper is not None
                    else "Unavailable"
                )
                patient_result = {
                    "Parameter": row.get("Standard_Name"),
                    "Value": row.get("Value"),
                    "Unit": row.get("Unit"),
                    "Reference_Range": reference_range,
                    "Classification": classification
                }
                batch_items.append({
                    "patient_result": patient_result,
                    "retrieved_chunks": chunks
                })
                result_indexes.append(len(results))
            elif not chunks:
                row["explanation"]["message"] = "No relevant knowledge was retrieved, so an explanation was not generated."
            else:
                row["explanation"]["message"] = "An explanation was not generated because no applicable classification is available."
        else:
            row["educational_context"] = {
                "status": "not_available",
                "items": [],
                "message": "Retrieval skipped because the parameter was not confidently matched."
            }
            row["explanation"]["message"] = "Explanation skipped because the parameter was not confidently matched."

        results.append(row)

    if batch_items:
        try:
            batch_explanations = generate_batch_explanations(batch_items)
            for batch_index, result_index in enumerate(result_indexes):
                results[result_index]["explanation"] = {
                    "status": "generated",
                    "text": batch_explanations[batch_index],
                    "message": None
                }
        except Exception:
            for result_index in result_indexes:
                results[result_index]["explanation"] = {
                    "status": "unavailable",
                    "text": None,
                    "message": (
                        "The automatic explanations could not be generated. "
                        "Check that Ollama is running and llama3.2:1b is available. "
                        "Report extraction and reference assessment are still provided."
                    )
                }

    return {
        "filename": filename,
        "total_extracted": len(results),
        "results": results,
        "notice": "Educational information only. This output is not a diagnosis. Missing report values are not imputed."
    }



if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Analyze a CBC report")
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--age", type=int, required=True)
    parser.add_argument("--sex", choices=["Male", "Female"], required=True)
    parser.add_argument("--lab", default="")
    args = parser.parse_args()

    from pathlib import Path

    result = analyze_report(args.pdf, args.age, args.sex, args.lab, Path(args.pdf).name)
    print(result)
