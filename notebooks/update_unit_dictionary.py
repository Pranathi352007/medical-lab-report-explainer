
import pandas as pd

file_path = "data/cbc_dataset/cbc_unit_dictionary.csv"

df = pd.read_csv(file_path)

new_units = [
    {
        "Standard_Name": "RBC",
        "Accepted_Unit": "million/µL",
        "Canonical_Unit": "10^6/uL",
        "Conversion_Factor": 1,
        "Unit_Status": "Verified"
    },
    {
        "Standard_Name": "RBC",
        "Accepted_Unit": "million/uL",
        "Canonical_Unit": "10^6/uL",
        "Conversion_Factor": 1,
        "Unit_Status": "Verified"
    },
    {
        "Standard_Name": "WBC",
        "Accepted_Unit": "/µL",
        "Canonical_Unit": "per cumm",
        "Conversion_Factor": 1,
        "Unit_Status": "Verified"
    },
    {
        "Standard_Name": "WBC",
        "Accepted_Unit": "/uL",
        "Canonical_Unit": "per cumm",
        "Conversion_Factor": 1,
        "Unit_Status": "Verified"
    },
    {
        "Standard_Name": "Platelet Count",
        "Accepted_Unit": "/µL",
        "Canonical_Unit": "per cumm",
        "Conversion_Factor": 1,
        "Unit_Status": "Verified"
    },
    {
        "Standard_Name": "Platelet Count",
        "Accepted_Unit": "/uL",
        "Canonical_Unit": "per cumm",
        "Conversion_Factor": 1,
        "Unit_Status": "Verified"
    }
]

new_df = pd.DataFrame(new_units)

combined_df = pd.concat([df, new_df], ignore_index=True)

combined_df = combined_df.drop_duplicates(
    subset=["Standard_Name", "Accepted_Unit"],
    keep="last"
)

combined_df.to_csv(file_path, index=False)

print("Unit dictionary updated successfully!")

print("\nUpdated entries:")
print(
    combined_df[
        combined_df["Standard_Name"].isin(
            ["RBC", "WBC", "Platelet Count"]
        )
    ].to_string(index=False)
)
