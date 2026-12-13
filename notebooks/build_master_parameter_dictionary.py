
import pandas as pd

parameters = [
    ["Hemoglobin", "Hb_g_dL", "g/dL", "Hemoglobin", "Hb", "Verified"],
    ["RBC", "RBC_10e6_uL", "10^6/uL", "RBC count", "RBC", "Verified"],
    ["Hematocrit", "HCT_pct", "%", "HCT/PCV", "HCT", "Verified"],
    ["MCV", "MCV_fL", "fL", "MCV", "MCV", "Verified"],
    ["MCH", "MCH_pg", "pg", "MCH", "MCH", "Verified"],
    ["MCHC", "MCHC_g_dL", "g/dL", "MCHC", "MCHC", "Verified"],
    ["RDW-CV", "RDW_CV_pct", "%", "RDW-CV", "RDW-CV", "Verified"],
    ["RDW-SD", "RDW_SD_fL", "fL", "RDW-SD", "RDW-SD", "Verified"],
    ["WBC", "WBC_per_cumm", "per cumm", "Total WBC count", "WBC", "Verified"],
    ["Neutrophils", "Neut_pct", "%", "Neutrophils", "Neutrophils", "Verified"],
    ["Lymphocytes", "Lymph_pct", "%", "Lymphocytes", "Lymphocytes", "Verified"],
    ["Monocytes", "Mono_pct", "%", "Monocytes", "Monocytes", "Verified"],
    ["Eosinophils", "Eos_pct", "%", "Eosinophils", "Eosinophils", "Verified"],
    ["Basophils", "Baso_pct", "%", "Basophils", "Basophils", "Verified"],
    ["Other Cells", "Other_Cells_pct", "%", "", "", "No benchmark mapping"],
    ["Absolute Neutrophils", "Neut_abs_per_cumm", "per cumm", "", "", "No benchmark mapping"],
    ["Absolute Lymphocytes", "Lymph_abs_per_cumm", "per cumm", "", "", "No benchmark mapping"],
    ["Absolute Monocytes", "Mono_abs_per_cumm", "per cumm", "", "", "No benchmark mapping"],
    ["Absolute Eosinophils", "Eos_abs_per_cumm", "per cumm", "Total circulating eosinophils", "", "Verified"],
    ["Absolute Basophils", "Baso_abs_per_cumm", "per cumm", "", "", "No benchmark mapping"],
    ["Platelet Count", "PLT_per_cumm", "per cumm", "Platelet count", "PLT", "Verified"],
    ["MPV", "MPV_fL", "fL", "MPV", "MPV", "Verified"],
    ["PDW-CV", "PDW_pct", "%", "PDW-CV", "", "Verified"],
    ["PDW-SD", "PDW_fL", "fL", "PDW-SD", "", "Verified"],
    ["Plateletcrit", "PCT_pct", "%", "Plateletcrit (PCT)", "PCT", "Verified"],
    ["P-LCR", "P_LCR_pct", "%", "P-LCR", "P-LCR", "Verified"],
    ["P-LCC", "P_LCC_per_cumm", "per cumm", "P-LCC", "", "Needs unit review"],
    ["ESR", "ESR_mm_hr", "mm/hr", "ESR (Westergren)", "", "Verified"]
]

columns = [
    "Standard_Name",
    "Dataset_Column",
    "Dataset_Unit",
    "Benchmark_A_Name",
    "Benchmark_B_Name",
    "Mapping_Status"
]

df = pd.DataFrame(parameters, columns=columns)

output_path = "data/cbc_dataset/cbc_master_parameter_dictionary.csv"

df.to_csv(output_path, index=False)

print("MASTER PARAMETER DICTIONARY CREATED")
print("Total parameters:", len(df))
print("\nDictionary contents:")
print(df.to_string(index=False))
print("\nSaved to:", output_path)
