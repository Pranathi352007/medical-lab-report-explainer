
import pandas as pd

file_path = "data/sample_reports/extracted_cbc_results.csv"

df = pd.read_csv(file_path)

parameter_mapping = {
    "Hb": "Hemoglobin",
    "HGB": "Hemoglobin",
    "Hemoglobin": "Hemoglobin",
    "RBC Count": "RBC",
    "RBC": "RBC",
    "WBC": "WBC",
    "TLC": "WBC",
    "Total WBC Count": "WBC",
    "HCT": "HCT",
    "Hematocrit": "HCT",
    "PLT": "Platelet Count",
    "Platelet Count": "Platelet Count"
}

df["Standard_Parameter"] = df["Parameter"].map(parameter_mapping)

print("STANDARDIZED CBC PARAMETERS")
print(df[["Parameter", "Standard_Parameter", "Value", "Unit"]].to_string(index=False))

print("\nUnrecognized parameters:")

print(
    df[df["Standard_Parameter"].isnull()]["Parameter"].to_list()
)

df.to_csv(
    "data/sample_reports/standardized_cbc_results.csv",
    index=False
)

print("\nStandardized results saved successfully!")
