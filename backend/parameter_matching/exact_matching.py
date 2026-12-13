
import pandas as pd
from .normalize import normalize_text

ALIAS_FILE = "data/cbc_dataset/cbc_parameter_alias_dictionary.csv"


def load_alias_dictionary():
    df = pd.read_csv(ALIAS_FILE)

    df["Normalized_Alias"] = df["Alias"].apply(normalize_text)

    return df


def exact_match(parameter_name, alias_df):

    normalized_name = normalize_text(parameter_name)

    matches = alias_df[
        alias_df["Normalized_Alias"] == normalized_name
    ]

    if matches.empty:
        return None

    standard_names = matches["Standard_Name"].dropna().unique()

    if len(standard_names) != 1:
        return {
            "Standard_Name": None,
            "Status": "Ambiguous"
        }

    return {
        "Standard_Name": standard_names[0],
        "Status": "Exact Match"
    }


if __name__ == "__main__":

    alias_df = load_alias_dictionary()

    test_names = [
        "Hb",
        "Hemoglobin",
        "RBC Count",
        "HCT/PCV",
        "WBC",
        "Unknown Parameter"
    ]

    print("EXACT MATCHING RESULTS")
    print("----------------------")

    for name in test_names:

        result = exact_match(name, alias_df)

        if result is None:
            print(name, "-> No exact match")
        else:
            print(name, "->", result)
