
import pandas as pd

from backend.pdf_processing.extract_text import extract_pdf_text
from backend.pdf_processing.extract_parameters import extract_cbc_parameters

from backend.parameter_matching.matching_engine import match_parameter
from backend.parameter_matching.exact_matching import load_alias_dictionary
from backend.parameter_matching.unit_matching import load_unit_dictionary

from backend.reference_classification.classification_engine import (
    classify_report_results
)

from backend.llm.llm_explainer import explain_patient_result


PDF_PATH = "data/sample_reports/sample_cbc.pdf"
LAB_NAME = "Unknown Laboratory"

PATIENT_AGE = 28
PATIENT_SEX = "Female"


def main():

    print("MEDICAL LAB REPORT & REFERENCE EXPLAINER")
    print("\nStarting the application...")

    # STEP 1: Extract PDF text

    print("\nExtracting PDF text...")

    extracted_text = extract_pdf_text(PDF_PATH)

    # STEP 2: Extract CBC parameters

    print("\nExtracting CBC parameters...")

    df = extract_cbc_parameters(extracted_text)

    print("\nEXTRACTED CBC PARAMETERS")
    print("=" * 60)
    print(df.to_string(index=False))

    # STEP 3: Load parameter dictionaries

    print("\nLoading parameter dictionaries...")

    alias_df = load_alias_dictionary()
    unit_df = load_unit_dictionary()

    # STEP 4: Match parameter names and units

    print("\nMatching CBC parameters...")

    matching_results = []

    for _, row in df.iterrows():

        result = match_parameter(
            row["Parameter"],
            row["Unit"],
            alias_df,
            unit_df
        )

        matching_results.append(result)

    matching_df = pd.DataFrame(matching_results)

    final_df = pd.concat(
        [df.reset_index(drop=True), matching_df],
        axis=1
    )

    print("\nPARAMETER MATCHING RESULTS")
    print("=" * 60)
    print(final_df.to_string(index=False))

    # STEP 5: Prepare accepted parameters for classification

    print("\nPreparing parameters for classification...")

    report_results = []

    accepted_indices = []

    for index, row in final_df.iterrows():

        if row["Final_Status"] == "Accepted":

            report_results.append({
                "Standard_Name": row["Standard_Name"],
                "Value": row["Value"],
                "Unit": row["Unit"]
            })

            accepted_indices.append(index)

    # STEP 6: Classify CBC results

    print("\nClassifying CBC results...")

    classified_results = classify_report_results(
        report_results,
        sex=PATIENT_SEX,
        age=PATIENT_AGE,
        lab_name=LAB_NAME
    )

    classification_df = pd.DataFrame(
        classified_results,
        index=accepted_indices
    )

    # Add classification columns without misaligning rows

    classification_columns = [
        "Lower_Limit",
        "Upper_Limit",
        "Reference_Source",
        "Reference_ID",
        "Selection_Status",
        "Classification"
    ]

    for column in classification_columns:
        final_df[column] = None

    for column in classification_columns:

        if column in classification_df.columns:

            final_df.loc[
                classification_df.index,
                column
            ] = classification_df[column]

    print("\nFINAL CBC CLASSIFICATION RESULTS")
    print("=" * 60)
    print(final_df.to_string(index=False))

    # STEP 7: Save classification results

    classification_path = (
        "data/sample_reports/classification_results.csv"
    )

    final_df.to_csv(
        classification_path,
        index=False
    )

    print("\nClassification results saved successfully!")

    # STEP 8: Generate medical explanations using RAG and LLM

    print("\nGenerating medical explanations...")

    explanations = []

    for _, row in final_df.iterrows():

        classification = row.get("Classification")

        if classification not in ["Low", "Normal", "High"]:

            explanations.append(
                "Explanation not generated because the result "
                "was not assessed."
            )

            continue

        lower_limit = row["Lower_Limit"]
        upper_limit = row["Upper_Limit"]

        if pd.isna(lower_limit) or pd.isna(upper_limit):

            explanations.append(
                "Explanation not generated because the "
                "reference range is unavailable."
            )

            continue

        reference_range = (
            f"{lower_limit} - {upper_limit} {row['Unit']}"
        )

        patient_result = {
            "Parameter": row["Standard_Name"],
            "Value": row["Value"],
            "Unit": row["Unit"],
            "Reference_Range": reference_range,
            "Classification": classification
        }

        print(
            f"\nGenerating explanation for "
            f"{row['Standard_Name']}..."
        )

        try:

            explanation = explain_patient_result(
                patient_result
            )

            explanations.append(explanation)

        except requests.exceptions.RequestException as error:

            print("LLM connection error:", error)

            explanations.append(
                "Explanation could not be generated because "
                "the LLM service was unavailable."
            )

        except Exception as error:

            print("Explanation error:", error)

            explanations.append(
                "An error occurred while generating the explanation."
            )

    # STEP 9: Save explanations

    final_df["Medical_Explanation"] = explanations

    explanation_path = (
        "data/sample_reports/medical_explanations.csv"
    )

    final_df.to_csv(
        explanation_path,
        index=False
    )

    print("\nMEDICAL EXPLANATIONS")
    print("=" * 60)

    for _, row in final_df.iterrows():

        print("\nParameter:", row["Standard_Name"])
        print("Classification:", row["Classification"])
        print("Explanation:")
        print(row["Medical_Explanation"])
        print("-" * 60)

    print("\nMedical explanations saved successfully!")

    print("\nAPPLICATION COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":

    import requests

    main()
