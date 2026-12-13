
import sys
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.parameter_matching.unit_matching import (
    load_unit_dictionary,
    check_unit
)

benchmark_a = pd.read_csv(
    PROJECT_ROOT / "data/cbc_dataset/benchmark_reference_set_A.csv"
)

unit_df = load_unit_dictionary()

rbc_rows = benchmark_a[
    benchmark_a["Range_ID"].isin(["A17", "A18"])
]

print("========== RBC UNIT DEBUG ==========")

for _, row in rbc_rows.iterrows():

    print("\nRange ID:", row["Range_ID"])
    print("Parameter Name:", row["Parameter_Name"])
    print("Dataset Column:", row["Dataset_Column"])
    print("Reference Unit:", row["Unit_In_Dataset"])

    standard_name = "RBC"

    for report_unit in [
        "10^6/uL",
        "million/µL",
        "million/uL"
    ]:

        result = check_unit(
            standard_name,
            report_unit,
            unit_df
        )

        print("\nReport Unit:", report_unit)
        print("Unit Result:", result)

print("\n========== DEBUG COMPLETED ==========")
