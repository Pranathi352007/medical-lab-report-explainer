import pandas as pd

file1 = "data/cbc_dataset/benchmark_reference_set_A.csv"
file2 = "data/cbc_dataset/benchmark_reference_set_B_Haq2026.csv"

df1 = pd.read_csv(file1)
df2 = pd.read_csv(file2)

print("BENCHMARK SET A")
print("Shape:", df1.shape)
print("Columns:", df1.columns.tolist())
print(df1.head(5).to_string(index=False))

print("\nBENCHMARK SET B")
print("Shape:", df2.shape)
print("Columns:", df2.columns.tolist())
print(df2.head(5).to_string(index=False))

print("\nBENCHMARK SET A - PARAMETERS")
print(df1["Parameter_Name"].value_counts())

print("\nBENCHMARK SET A - FLAGGING STATUS")
print(df1["Use_For_Flagging"].value_counts())

print("\nBENCHMARK SET A - VERIFICATION STATUS")
print(df1["Verification_Status"].value_counts())

print("\nBENCHMARK SET B - PARAMETERS")
print(df2["Parameter"].value_counts())

print("\nBENCHMARK SET B - SEX GROUPS")
print(df2["Sex_Group"].value_counts())