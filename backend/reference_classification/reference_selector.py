
import pandas as pd

from backend.reference_classification.reference_loader import (
    load_lab_hb_ranges,
    load_benchmark_a,
    load_benchmark_b
)

from backend.parameter_matching.unit_matching import (
    load_unit_dictionary,
    check_unit
)


# Maps Benchmark A dataset columns to our standard parameter names
DATASET_COLUMN_MAPPING = {
    "RBC_10e6_uL": "RBC",
    "Hb_g_dL": "Hemoglobin",
    "HCT_pct": "Hematocrit",
    "WBC_per_cumm": "WBC",
    "PLT_per_cumm": "Platelet Count",
    "MCV_fL": "MCV",
    "MCH_pg": "MCH",
    "MCHC_g_dL": "MCHC",
    "RDW_CV_pct": "RDW-CV",
    "RDW_SD_fL": "RDW-SD",
    "MPV_fL": "MPV",
    "Neut_pct": "Neutrophils",
    "Lymph_pct": "Lymphocytes",
    "Mono_pct": "Monocytes",
    "Eos_pct": "Eosinophils",
    "Baso_pct": "Basophils",
    "P_LCR_pct": "P-LCR",
    "PCT_pct": "Plateletcrit (PCT)",
    "PDW_pct": "PDW-CV",
    "PDW_fL": "PDW-SD",
    "ESR_mm_hr": "ESR (Westergren)",
    "P_LCC_per_cumm": "P-LCC",
    "Eos_abs_per_cumm": "Absolute Eosinophils"
}


def normalize_text(value):

    if pd.isna(value):
        return ""

    return str(value).strip().lower()


def select_lab_hb_range(lab_name, sex, unit, hb_ranges):

    if not lab_name or not sex or not unit:
        return None

    lab_name = normalize_text(lab_name)
    sex = normalize_text(sex)

    matches = hb_ranges[
        hb_ranges["Lab_Name_Final"].apply(normalize_text) == lab_name
    ]

    if len(matches) != 1:
        return None

    row = matches.iloc[0]

    if normalize_text(row["Confidence"]) != "high":
        return None

    if normalize_text(row["Unit_printed"]) != normalize_text(unit):
        return None

    if sex in ["male", "m"]:
        lower = row["Male_low"]
        upper = row["Male_high"]

    elif sex in ["female", "f"]:
        lower = row["Female_low"]
        upper = row["Female_high"]

    else:
        return None

    if pd.isna(lower) or pd.isna(upper):
        return None

    return {
        "Lower_Limit": float(lower),
        "Upper_Limit": float(upper),
        "Unit": row["Unit_printed"],
        "Source": "Lab-specific Hb ranges",
        "Reference_ID": row["Lab_Name_Final"],
        "Selection_Status": "Selected"
    }


def select_benchmark_a(parameter, sex, age, unit, benchmark_a):

    if not parameter or not sex or age is None or not unit:
        return None

    try:
        age = float(age)
    except (ValueError, TypeError):
        return None

    parameter = normalize_text(parameter)
    sex = normalize_text(sex)

    # Convert Benchmark A dataset columns to standard parameter names
    benchmark_a = benchmark_a.copy()

    benchmark_a["Standard_Name"] = (
        benchmark_a["Dataset_Column"]
        .map(DATASET_COLUMN_MAPPING)
    )

    # Match using the standard parameter name
    matches = benchmark_a[
        benchmark_a["Standard_Name"].apply(normalize_text) == parameter
    ]

    # Check source verification and flagging eligibility
    matches = matches[
        (matches["Verification_Status"].apply(normalize_text) == "verified")
        & (matches["Use_For_Flagging"].apply(normalize_text) == "adults_only")
    ]

    # Check patient's sex
    matches = matches[
        matches["Applicable_Sex"].apply(normalize_text).isin(
            [sex, "all", "both", "male/female"]
        )
    ]

    # Check adult applicability
    if age < 18:
        return None

    age_groups = matches["Applicable_Age_Group"].apply(normalize_text)

    matches = matches[
        age_groups.str.contains("adult", na=False)
    ]

    # Check unit compatibility
    unit_df = load_unit_dictionary()

    compatible_matches = []

    for _, row in matches.iterrows():

        standard_name = row["Standard_Name"]

        unit_result = check_unit(
            standard_name,
            unit,
            unit_df
        )

        if unit_result["Unit_Status"] == "Compatible":
            compatible_matches.append(row["Range_ID"])

    matches = matches[
        matches["Range_ID"].isin(compatible_matches)
    ]

    # Select only when exactly one eligible range remains
    if len(matches) != 1:
        return None

    row = matches.iloc[0]

    if pd.isna(row["Lower_Limit"]) or pd.isna(row["Upper_Limit"]):
        return None

    return {
        "Lower_Limit": float(row["Lower_Limit"]),
        "Upper_Limit": float(row["Upper_Limit"]),
        "Unit": row["Unit_In_Dataset"],
        "Source": "Benchmark A",
        "Reference_ID": row["Range_ID"],
        "Selection_Status": "Selected - Adult Applicability Assumption"
    }


def select_benchmark_b(parameter, sex, unit, benchmark_b):

    if not parameter or not sex or not unit:
        return None

    parameter = normalize_text(parameter)
    sex = normalize_text(sex)
    unit = normalize_text(unit)

    matches = benchmark_b[
        benchmark_b["Parameter"].apply(normalize_text) == parameter
    ]

    matches = matches[
        matches["Unit_in_dataset"].apply(normalize_text) == unit
    ]

    matches = matches[
        matches["Sex_Group"].apply(normalize_text).isin(["all", sex])
    ]

    if len(matches) != 1:
        return None

    row = matches.iloc[0]

    return {
        "Lower_Limit": float(row["Lower_Limit"]),
        "Upper_Limit": float(row["Upper_Limit"]),
        "Unit": row["Unit_in_dataset"],
        "Source": "Benchmark B",
        "Reference_ID": parameter,
        "Selection_Status": "Candidate Only - Age Applicability Not Established"
    }


def select_reference_range(
    parameter,
    sex,
    age,
    unit,
    lab_name=None
):

    hb_ranges = load_lab_hb_ranges()
    benchmark_a = load_benchmark_a()
    benchmark_b = load_benchmark_b()

    parameter = normalize_text(parameter)

    # First priority: Lab-specific Hb range
    if parameter == "hemoglobin" and lab_name:

        result = select_lab_hb_range(
            lab_name,
            sex,
            unit,
            hb_ranges
        )

        if result is not None:
            return result

    # Second priority: Benchmark A
    result = select_benchmark_a(
        parameter,
        sex,
        age,
        unit,
        benchmark_a
    )

    if result is not None:
        return result

    # Third priority: Benchmark B
    result = select_benchmark_b(
        parameter,
        sex,
        unit,
        benchmark_b
    )

    if result is not None:
        return result

    return {
        "Lower_Limit": None,
        "Upper_Limit": None,
        "Unit": None,
        "Source": None,
        "Reference_ID": None,
        "Selection_Status": "Not Assessed"
    }


if __name__ == "__main__":

    test_cases = [
        {
            "parameter": "Hemoglobin",
            "sex": "Female",
            "age": 28,
            "unit": "g/dL",
            "lab_name": None
        },
        {
            "parameter": "RBC",
            "sex": "Female",
            "age": 28,
            "unit": "10^6/uL",
            "lab_name": None
        }
    ]

    for test in test_cases:

        print("\nREFERENCE RANGE SELECTION RESULT")
        print("--------------------------------")

        print("Test Parameter:", test["parameter"])

        result = select_reference_range(**test)

        for key, value in result.items():
            print(f"{key}: {value}")
