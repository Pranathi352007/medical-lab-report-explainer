
import pandas as pd

from .exact_matching import load_alias_dictionary, exact_match
from .fuzzy_matching import fuzzy_match
from .unit_matching import load_unit_dictionary, check_unit


AUTO_ACCEPT_SCORE = 90
MANUAL_REVIEW_SCORE = 75


def match_parameter(parameter_name, report_unit, alias_df, unit_df, *, require_unit=True):

    exact_result = exact_match(parameter_name, alias_df)

    if exact_result is not None:

        if exact_result["Status"] == "Ambiguous":
            return {
                "Input_Parameter": parameter_name,
                "Standard_Name": None,
                "Score": 100,
                "Matching_Method": "Exact",
                "Unit_Status": "Not checked",
                "Final_Status": "Manual Review"
            }

        standard_name = exact_result["Standard_Name"]
        score = 100
        method = "Exact"

    else:

        fuzzy_results = fuzzy_match(parameter_name, alias_df)

        if not fuzzy_results:
            return {
                "Input_Parameter": parameter_name,
                "Standard_Name": None,
                "Score": 0,
                "Matching_Method": "None",
                "Unit_Status": "Not checked",
                "Final_Status": "Unmatched"
            }

        best_match = fuzzy_results[0]

        standard_name = best_match["Standard_Name"]
        score = best_match["Similarity_Score"]
        method = "Fuzzy"

        other_candidates = {
            result["Standard_Name"]
            for result in fuzzy_results
            if result["Similarity_Score"] == score
        }

        if len(other_candidates) > 1:
            return {
                "Input_Parameter": parameter_name,
                "Standard_Name": None,
                "Score": score,
                "Matching_Method": method,
                "Unit_Status": "Not checked",
                "Final_Status": "Manual Review"
            }

    # A chat question may name a parameter without supplying a unit.
    # Do not invent a unit or treat its absence as a PDF validation success.
    if not require_unit and (report_unit is None or not str(report_unit).strip()):
        return {
            "Input_Parameter": parameter_name,
            "Standard_Name": standard_name,
            "Score": score,
            "Matching_Method": method,
            "Unit_Status": "Not provided",
            "Final_Status": "Accepted" if score >= AUTO_ACCEPT_SCORE else "Manual Review"
        }

    unit_result = check_unit(
        standard_name,
        report_unit,
        unit_df
    )

    unit_status = unit_result["Unit_Status"]

    if unit_status != "Compatible":
        final_status = "Manual Review"

    elif method == "Exact" and score == 100:
        final_status = "Accepted"

    elif score >= AUTO_ACCEPT_SCORE:
        final_status = "Accepted"

    elif score >= MANUAL_REVIEW_SCORE:
        final_status = "Manual Review"

    else:
        final_status = "Unmatched"

    return {
        "Input_Parameter": parameter_name,
        "Standard_Name": standard_name,
        "Score": score,
        "Matching_Method": method,
        "Unit_Status": unit_status,
        "Final_Status": final_status
    }


if __name__ == "__main__":

    alias_df = load_alias_dictionary()
    unit_df = load_unit_dictionary()

    test_cases = [
        ("Hemoglobin", "g/dL"),
        ("Hb", "g/dL"),
        ("Heamoglobin", "g/dL"),
        ("RBC Count", "million/uL"),
        ("MCV", "fL"),
        ("Unknown Parameter", "unknown")
    ]

    print("FINAL PARAMETER MATCHING RESULTS")
    print("--------------------------------")

    results = []

    for parameter, unit in test_cases:

        result = match_parameter(
            parameter,
            unit,
            alias_df,
            unit_df
        )

        results.append(result)

    result_df = pd.DataFrame(results)

    print(result_df.to_string(index=False))

    result_df.to_csv(
        "data/sample_reports/parameter_matching_results.csv",
        index=False
    )

    print("\nResults saved successfully!")
