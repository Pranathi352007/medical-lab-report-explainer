
import pandas as pd

file_path = "data/sample_reports/extracted_cbc_results.csv"

df = pd.read_csv(file_path)

print("EXTRACTION VALIDATION")
print("--------------------")

# Check required columns
required_columns = ["Parameter", "Value", "Unit"]

for column in required_columns:
    if column in df.columns:
        print(column, "- Available")
    else:
        print(column, "- Missing")

if all(column in df.columns for column in required_columns):

    # Check missing values
    print("\nMissing values:")
    print(df.isnull().sum())

    # Check numeric values
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")

    print("\nInvalid numeric values:")
    print(df[df["Value"].isnull()])

    # Check empty units
    print("\nMissing units:")
    print(df[df["Unit"].isnull() | (df["Unit"].astype(str).str.strip() == "")])

    # Check duplicate parameters
    print("\nDuplicate parameters:")
    duplicates = df[df.duplicated(subset=["Parameter"], keep=False)]

    if duplicates.empty:
        print("No duplicate parameters found.")
    else:
        print(duplicates.to_string(index=False))

    print("\nTotal extracted parameters:", len(df))
