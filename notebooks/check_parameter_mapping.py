import pandas as pd

file_path = "data/cbc_dataset/benchmark_reference_set_A.csv"
df = pd.read_csv(file_path)

print("PARAMETER MAPPING")

print(
    df[["Parameter_Name", "Dataset_Column"]]
    .drop_duplicates()
    .sort_values("Parameter_Name")
    .to_string(index=False)
)

print("\nRECORDS NOT ELIGIBLE FOR FLAGGING")

print(
    df[df["Use_For_Flagging"] != "Adults_Only"][
        ["Range_ID", "Parameter_Name", "Use_For_Flagging", "Note"]
    ].to_string(index=False)
)

print("\nINCONSISTENT RECORDS")

print(
    df[df["Verification_Status"] != "VERIFIED"][
        ["Range_ID", "Parameter_Name", "Verification_Status", "Verification_Detail"]
    ].to_string(index=False)
)