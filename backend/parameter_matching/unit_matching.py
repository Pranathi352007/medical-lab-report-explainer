
import pandas as pd
import re

UNIT_FILE = "data/cbc_dataset/cbc_unit_dictionary.csv"


def normalize_unit(unit):

    if pd.isna(unit):
        return ""

    unit = str(unit).lower().strip()

    unit = unit.replace("μ", "µ")
    unit = unit.replace(" ", "")
    unit = unit.replace("microliter", "ul")
    unit = unit.replace("microlitre", "ul")

    return unit


def load_unit_dictionary():

    df = pd.read_csv(UNIT_FILE)

    df["Normalized_Accepted_Unit"] = (
        df["Accepted_Unit"].apply(normalize_unit)
    )

    return df


def check_unit(standard_name, report_unit, unit_df):

    normalized_report_unit = normalize_unit(report_unit)

    matches = unit_df[
        unit_df["Standard_Name"].str.lower() == standard_name.lower()
    ]

    if matches.empty:
        return {
            "Unit_Status": "No unit definition available",
            "Canonical_Unit": None
        }

    accepted_units = matches["Normalized_Accepted_Unit"].tolist()

    if normalized_report_unit not in accepted_units:
        return {
            "Unit_Status": "Unit mismatch or unknown",
            "Canonical_Unit": None
        }

    matched_row = matches[
        matches["Normalized_Accepted_Unit"] == normalized_report_unit
    ].iloc[0]

    if matched_row["Unit_Status"] != "Verified":
        return {
            "Unit_Status": "Manual review required",
            "Canonical_Unit": matched_row["Canonical_Unit"]
        }

    return {
        "Unit_Status": "Compatible",
        "Canonical_Unit": matched_row["Canonical_Unit"]
    }


if __name__ == "__main__":

    unit_df = load_unit_dictionary()

    test_cases = [
        ("Hemoglobin", "g/dL"),
        ("RBC", "million/uL"),
        ("MCV", "fL"),
        ("WBC", "per cumm"),
        ("Hemoglobin", "g/L"),
        ("P-LCC", "per cumm")
    ]

    print("UNIT MATCHING RESULTS")
    print("---------------------")

    for parameter, unit in test_cases:

        result = check_unit(parameter, unit, unit_df)

        print(
            parameter,
            "|",
            unit,
            "->",
            result
        )
