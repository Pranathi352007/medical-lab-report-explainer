
import pandas as pd

dataset = pd.read_csv(
    "data/cbc_dataset/cbc_reports_bangladesh_deidentified.csv"
)

benchmark_a = pd.read_csv(
    "data/cbc_dataset/benchmark_reference_set_A.csv"
)

benchmark_b = pd.read_csv(
    "data/cbc_dataset/benchmark_reference_set_B_Haq2026.csv"
)

print("\n========== MAIN DATASET PARAMETERS ==========")

for column in dataset.columns:
    print(column)

print("\n========== BENCHMARK A PARAMETERS ==========")

print(
    benchmark_a[
        ["Parameter_Name", "Dataset_Column", "Unit_In_Dataset"]
    ].drop_duplicates().to_string(index=False)
)

print("\n========== BENCHMARK B PARAMETERS ==========")

print(
    benchmark_b[
        ["Parameter", "Unit_in_dataset", "Sex_Group"]
    ].drop_duplicates().to_string(index=False)
)
