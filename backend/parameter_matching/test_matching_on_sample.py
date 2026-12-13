
import pandas as pd

from matching_engine import (
    load_alias_dictionary,
    load_unit_dictionary,
    match_parameter
)

INPUT_FILE = "data/sample_reports/extracted_cbc_results.csv"

OUTPUT_FILE = "data/sample_reports/parameter_matching_results.csv"


def test_sample_report():

    report_df = pd.read_csv(INPUT_FILE)

    alias_df = load_alias_dictionary()
    unit_df = load_unit_dictionary()

    results = []

    for _, row in report_df.iterrows():

        result = match_parameter(
            row["Parameter"],
            row["Unit"],
            alias_df,
            unit_df
        )

        result["Extracted_Value"] = row["Value"]
        result["Original_Unit"] = row["Unit"]

        results.append(result)

    result_df = pd.DataFrame(results)

    print("\nCBC PARAMETER MATCHING RESULTS")
    print("--------------------------------")

    print(result_df.to_string(index=False))

    print("\nMATCHING SUMMARY")
    print("----------------")

    print(
        result_df["Final_Status"]
        .value_counts()
        .to_string()
    )

    print("\nTOTAL PARAMETERS:", len(result_df))

    result_df.to_csv(OUTPUT_FILE, index=False)

    print("\nResults saved successfully!")
    print("Output file:", OUTPUT_FILE)


if __name__ == "__main__":
    test_sample_report()
