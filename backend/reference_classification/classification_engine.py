
from backend.reference_classification.reference_selector import (
    select_reference_range
)

from backend.reference_classification.result_classifier import (
    classify_result
)


def classify_report_results(
    report_results,
    sex,
    age,
    lab_name=None
):

    classified_results = []

    approved_statuses = [
        "Selected",
        "Selected - Adult Applicability Assumption"
    ]

    for item in report_results:

        parameter = item.get("Standard_Name")
        value = item.get("Value")
        unit = item.get("Unit")

        reference_range = select_reference_range(
            parameter=parameter,
            sex=sex,
            age=age,
            unit=unit,
            lab_name=lab_name
        )

        selection_status = reference_range["Selection_Status"]

        if selection_status in approved_statuses:
            classification = classify_result(
                value,
                reference_range
            )
        else:
            classification = "Not Assessed"

        result = {
            "Parameter": parameter,
            "Value": value,
            "Unit": unit,
            "Lower_Limit": reference_range["Lower_Limit"],
            "Upper_Limit": reference_range["Upper_Limit"],
            "Reference_Source": reference_range["Source"],
            "Reference_ID": reference_range["Reference_ID"],
            "Selection_Status": selection_status,
            "Classification": classification
        }

        classified_results.append(result)

    return classified_results


if __name__ == "__main__":

    patient_sex = "Female"
    patient_age = 28
    patient_lab = None

    report_results = [
        {
            "Standard_Name": "Hemoglobin",
            "Value": 11.2,
            "Unit": "g/dL"
        },
        {
            "Standard_Name": "RBC",
            "Value": 4.5,
            "Unit": "10^6/uL"
        },
        {
            "Standard_Name": "WBC",
            "Value": 7500,
            "Unit": "per cumm"
        }
    ]

    results = classify_report_results(
        report_results,
        patient_sex,
        patient_age,
        patient_lab
    )

    print("\nCBC CLASSIFICATION RESULTS")
    print("=" * 60)

    for result in results:

        print("\nParameter:", result["Parameter"])
        print("Value:", result["Value"], result["Unit"])

        print(
            "Reference Range:",
            result["Lower_Limit"],
            "-",
            result["Upper_Limit"]
        )

        print("Source:", result["Reference_Source"])
        print("Reference ID:", result["Reference_ID"])
        print("Selection Status:", result["Selection_Status"])
        print("Classification:", result["Classification"])
