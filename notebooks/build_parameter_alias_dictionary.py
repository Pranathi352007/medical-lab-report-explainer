
import pandas as pd

aliases = [
    ["Hemoglobin", "Hemoglobin", "Standard name", "Verified"],
    ["Hemoglobin", "Hb", "Benchmark B", "Verified"],
    ["Hemoglobin", "Hb_g_dL", "Dataset column", "Verified"],
    ["Hemoglobin", "Hemoglobin", "Benchmark A", "Verified"],

    ["RBC", "RBC", "Benchmark B", "Verified"],
    ["RBC", "RBC count", "Benchmark A", "Verified"],
    ["RBC", "RBC_10e6_uL", "Dataset column", "Verified"],

    ["Hematocrit", "Hematocrit", "Standard name", "Verified"],
    ["Hematocrit", "HCT", "Benchmark B", "Verified"],
    ["Hematocrit", "HCT/PCV", "Benchmark A", "Verified"],
    ["Hematocrit", "HCT_pct", "Dataset column", "Verified"],

    ["MCV", "MCV", "Benchmark A and B", "Verified"],
    ["MCV", "MCV_fL", "Dataset column", "Verified"],

    ["MCH", "MCH", "Benchmark A and B", "Verified"],
    ["MCH", "MCH_pg", "Dataset column", "Verified"],

    ["MCHC", "MCHC", "Benchmark A and B", "Verified"],
    ["MCHC", "MCHC_g_dL", "Dataset column", "Verified"],

    ["RDW-CV", "RDW-CV", "Benchmark A and B", "Verified"],
    ["RDW-CV", "RDW_CV_pct", "Dataset column", "Verified"],

    ["RDW-SD", "RDW-SD", "Benchmark A and B", "Verified"],
    ["RDW-SD", "RDW_SD_fL", "Dataset column", "Verified"],

    ["WBC", "WBC", "Benchmark B", "Verified"],
    ["WBC", "Total WBC count", "Benchmark A", "Verified"],
    ["WBC", "WBC_per_cumm", "Dataset column", "Verified"],

    ["Neutrophils", "Neutrophils", "Benchmark A and B", "Verified"],
    ["Neutrophils", "Neut_pct", "Dataset column", "Verified"],

    ["Lymphocytes", "Lymphocytes", "Benchmark A and B", "Verified"],
    ["Lymphocytes", "Lymph_pct", "Dataset column", "Verified"],

    ["Monocytes", "Monocytes", "Benchmark A and B", "Verified"],
    ["Monocytes", "Mono_pct", "Dataset column", "Verified"],

    ["Eosinophils", "Eosinophils", "Benchmark A and B", "Verified"],
    ["Eosinophils", "Eos_pct", "Dataset column", "Verified"],

    ["Basophils", "Basophils", "Benchmark A and B", "Verified"],
    ["Basophils", "Baso_pct", "Dataset column", "Verified"],

    ["Platelet Count", "PLT", "Benchmark B", "Verified"],
    ["Platelet Count", "Platelet count", "Benchmark A", "Verified"],
    ["Platelet Count", "PLT_per_cumm", "Dataset column", "Verified"],

    ["MPV", "MPV", "Benchmark A and B", "Verified"],
    ["MPV", "MPV_fL", "Dataset column", "Verified"],

    ["Plateletcrit", "PCT", "Benchmark B", "Verified"],
    ["Plateletcrit", "Plateletcrit (PCT)", "Benchmark A", "Verified"],
    ["Plateletcrit", "PCT_pct", "Dataset column", "Verified"],

    ["P-LCR", "P-LCR", "Benchmark A and B", "Verified"],
    ["P-LCR", "P_LCR_pct", "Dataset column", "Verified"],

    ["PDW-CV", "PDW-CV", "Benchmark A", "Verified"],
    ["PDW-CV", "PDW_pct", "Dataset column", "Verified"],

    ["PDW-SD", "PDW-SD", "Benchmark A", "Verified"],
    ["PDW-SD", "PDW_fL", "Dataset column", "Verified"],

    ["ESR", "ESR (Westergren)", "Benchmark A", "Verified"],
    ["ESR", "ESR_mm_hr", "Dataset column", "Verified"],

    ["Absolute Eosinophils", "Total circulating eosinophils", "Benchmark A", "Verified"],
    ["Absolute Eosinophils", "Eos_abs_per_cumm", "Dataset column", "Verified"]
]

columns = [
    "Standard_Name",
    "Alias",
    "Alias_Source",
    "Verification_Status"
]

df = pd.DataFrame(aliases, columns=columns)

df["Normalized_Alias"] = (
    df["Alias"]
    .str.lower()
    .str.replace(r"[^a-z0-9]", "", regex=True)
)

df = df.drop_duplicates(
    subset=["Standard_Name", "Normalized_Alias"]
)

output_path = "data/cbc_dataset/cbc_parameter_alias_dictionary.csv"

df.to_csv(output_path, index=False)

print("PARAMETER ALIAS DICTIONARY CREATED")
print("Total aliases:", len(df))
print("\nAlias dictionary:")
print(df.to_string(index=False))
print("\nSaved to:", output_path)
