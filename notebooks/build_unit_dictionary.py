
import pandas as pd

units = [
    ["Hemoglobin", "g/dL", "g/dL", 1.0, "Verified"],
    ["RBC", "10^6/uL", "10^6/uL", 1.0, "Verified"],
    ["RBC", "million/uL", "10^6/uL", 1.0, "Verified"],
    ["Hematocrit", "%", "%", 1.0, "Verified"],
    ["MCV", "fL", "fL", 1.0, "Verified"],
    ["MCH", "pg", "pg", 1.0, "Verified"],
    ["MCHC", "g/dL", "g/dL", 1.0, "Verified"],
    ["RDW-CV", "%", "%", 1.0, "Verified"],
    ["RDW-SD", "fL", "fL", 1.0, "Verified"],
    ["WBC", "per cumm", "per cumm", 1.0, "Verified"],
    ["Neutrophils", "%", "%", 1.0, "Verified"],
    ["Lymphocytes", "%", "%", 1.0, "Verified"],
    ["Monocytes", "%", "%", 1.0, "Verified"],
    ["Eosinophils", "%", "%", 1.0, "Verified"],
    ["Basophils", "%", "%", 1.0, "Verified"],
    ["Absolute Neutrophils", "per cumm", "per cumm", 1.0, "Verified"],
    ["Absolute Lymphocytes", "per cumm", "per cumm", 1.0, "Verified"],
    ["Absolute Monocytes", "per cumm", "per cumm", 1.0, "Verified"],
    ["Absolute Eosinophils", "per cumm", "per cumm", 1.0, "Verified"],
    ["Absolute Basophils", "per cumm", "per cumm", 1.0, "Verified"],
    ["Platelet Count", "per cumm", "per cumm", 1.0, "Verified"],
    ["MPV", "fL", "fL", 1.0, "Verified"],
    ["PDW-CV", "%", "%", 1.0, "Verified"],
    ["PDW-SD", "fL", "fL", 1.0, "Verified"],
    ["Plateletcrit", "%", "%", 1.0, "Verified"],
    ["P-LCR", "%", "%", 1.0, "Verified"],
    ["ESR", "mm/hr", "mm/hr", 1.0, "Verified"],
    ["P-LCC", "per cumm", "per cumm", None, "Needs unit review"]
]

columns = [
    "Standard_Name",
    "Accepted_Unit",
    "Canonical_Unit",
    "Conversion_Factor",
    "Unit_Status"
]

df = pd.DataFrame(units, columns=columns)

output_path = "data/cbc_dataset/cbc_unit_dictionary.csv"

df.to_csv(output_path, index=False)

print("CBC UNIT DICTIONARY CREATED")
print("Total unit entries:", len(df))
print("\nUnit dictionary:")
print(df.to_string(index=False))
print("\nSaved to:", output_path)
