import os
import tempfile

import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware

from backend.pdf_processing.extract_text import extract_pdf_text
from backend.pdf_processing.extract_parameters import extract_cbc_parameters
from backend.parameter_matching.matching_engine import match_parameter
from backend.parameter_matching.exact_matching import load_alias_dictionary
from backend.parameter_matching.unit_matching import load_unit_dictionary
from backend.reference_classification.classification_engine import classify_report_results
from backend.rag.retriever import retrieve_information
from backend.llm.llm_explainer import generate_batch_explanations
from backend.llm.chat_answer import generate_report_answer

app = FastAPI(title="LabWise CBC Report API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 10 * 1024 * 1024


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    report_context: list[dict] = Field(min_length=1, max_length=40)


@app.post("/api/chat")
def chat_about_report(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Enter a question.")

    allowed_fields = {
        "Parameter", "Standard_Name", "Value", "Unit",
        "Lower_Limit", "Upper_Limit", "Classification",
        "Selection_Status", "Reference_Source"
    }
    safe_report_context = []
    for item in request.report_context:
        safe_item = {
            key: value for key, value in item.items()
            if key in allowed_fields
        }
        if safe_item:
            safe_report_context.append(safe_item)

    if not safe_report_context:
        raise HTTPException(
            status_code=400,
            detail="No usable report information was supplied. Upload and analyze a CBC report first."
        )

    try:
        retrieved_chunks = retrieve_information(question, top_k=4)
        if not retrieved_chunks:
            return {
                "answer": (
                    "I could not find relevant educational information in the current "
                    "knowledge base to answer that question. You can ask about a CBC "
                    "parameter or a value shown in your uploaded report."
                ),
                "sources": [],
                "retrieval_status": "no_relevant_information"
            }

        answer = generate_report_answer(
            question,
            safe_report_context,
            retrieved_chunks
        )
        sources = []
        seen_sources = set()
        for chunk in retrieved_chunks:
            source = chunk.get("source", "Unknown source")
            if source not in seen_sources:
                seen_sources.add(source)
                sources.append({
                    "source": source,
                    "content": chunk.get("content", "")
                })

        return {
            "answer": answer,
            "sources": sources,
            "retrieval_status": "retrieved"
        }
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=(
                "The question could not be answered right now. Check that the "
                "RAG knowledge base and Ollama model are available. "
                f"Technical detail: {str(error)}"
            )
        )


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


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "LabWise API is running"}


@app.post("/api/analyze")
async def analyze_report(
    file: UploadFile = File(...),
    patient_age: int = Form(...),
    sex: str = Form(...),
    lab_name: str = Form("")
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")
    if patient_age < 0 or patient_age > 120:
        raise HTTPException(status_code=400, detail="Enter a valid patient age.")
    if sex not in ["Male", "Female"]:
        raise HTTPException(
            status_code=400,
            detail="Select Male or Female so applicable reference ranges can be checked."
        )

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="PDF must be 10 MB or smaller.")
    if not content.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        extracted_text = extract_pdf_text(temp_path)
        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No selectable text was found. Scanned PDFs need OCR support, which is not enabled yet."
            )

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
            classified = classify_report_results(
                report_results,
                sex=sex,
                age=patient_age,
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
            "filename": file.filename,
            "total_extracted": len(results),
            "results": results,
            "notice": "Educational information only. This output is not a diagnosis. Missing report values are not imputed."
        }

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not process this report: {str(error)}"
        )
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
