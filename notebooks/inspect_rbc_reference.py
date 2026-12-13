
import pandas as pd

folder = "data/cbc_dataset/"

benchmark_a = pd.read_csv(
    folder + "benchmark_reference_set_A.csv"
)

benchmark_b = pd.read_csv(
    folder + "benchmark_reference_set_B_Haq2026.csv"
)

print("========== RBC IN BENCHMARK A ==========")

print(
    benchmark_a[
        benchmark_a["Parameter_Name"].str.contains(
            "RBC", case=False, na=False
        )
    ].to_string(index=False)
)

print("\n========== RBC IN BENCHMARK B ==========")

print(
    benchmark_b[
        benchmark_b["Parameter"].str.contains(
            "RBC", case=False, na=False
        )
    ].to_string(index=False)
)

print("\n========== RBC UNIT DICTIONARY ==========")

units = pd.read_csv(
    folder + "cbc_unit_dictionary.csv"
)

print(
    units[
        units["Standard_Name"].str.contains(
            "RBC", case=False, na=False
        )
    ].to_string(index=False)
)
