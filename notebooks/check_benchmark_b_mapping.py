import pandas as pd

file1 = "data/cbc_dataset/benchmark_reference_set_B_Haq2026.csv"
file2 = "data/cbc_dataset/cbc_reports_bangladesh_deidentified.csv"

benchmark = pd.read_csv(file1)
dataset = pd.read_csv(file2)

parameter_mapping = {
    "RBC": "RBC_10e6_uL",
    "Hb": "Hb_g_dL",
    "HCT": "HCT_pct",
    "MCHC": "MCHC_g_dL",
    "MCV": "MCV_fL",
    "MCH": "MCH_pg",
    "RDW-SD": "RDW_SD_fL",
    "RDW-CV": "RDW_CV_pct",
    "WBC": "WBC_per_cumm",
    "Neutrophils": "Neut_pct",
    "Lymphocytes": "Lymph_pct",
    "Monocytes": "Mono_pct",
    "Eosinophils": "Eos_pct",
    "Basophils": "Baso_pct",
    "PLT": "PLT_per_cumm",
    "MPV": "MPV_fL",
    "P-LCR": "P_LCR_pct",
    "PCT": "PCT_pct"
}

print("BENCHMARK B PARAMETER MAPPING")

for parameter in benchmark["Parameter"].unique():
    column = parameter_mapping.get(parameter)

    if column in dataset.columns:
        print(parameter, "->", column)
    else:
        print(parameter, "-> Mapping not found")

print("\nBENCHMARK B REFERENCE RANGES")
print(
    benchmark[
        ["Parameter", "Sex_Group", "Lower_Limit", "Upper_Limit", "Unit_in_dataset"]
    ].to_string(index=False)
)