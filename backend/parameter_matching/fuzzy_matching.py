
import pandas as pd
from rapidfuzz import process, fuzz
from .normalize import normalize_text

ALIAS_FILE = "data/cbc_dataset/cbc_parameter_alias_dictionary.csv"


def load_alias_dictionary():
    df = pd.read_csv(ALIAS_FILE)

    df["Normalized_Alias"] = df["Alias"].apply(normalize_text)

    return df


def fuzzy_match(parameter_name, alias_df):

    normalized_name = normalize_text(parameter_name)

    aliases = alias_df["Normalized_Alias"].dropna().unique().tolist()

    matches = process.extract(
        normalized_name,
        aliases,
        scorer=fuzz.ratio,
        limit=5,
        score_cutoff=75
    )

    results = []

    for alias, score, index in matches:

        matched_rows = alias_df[
            alias_df["Normalized_Alias"] == alias
        ]

        standard_names = matched_rows["Standard_Name"].dropna().unique()

        for standard_name in standard_names:

            results.append({
                "Standard_Name": standard_name,
                "Matched_Alias": alias,
                "Similarity_Score": round(score, 2)
            })

    results.sort(
        key=lambda x: x["Similarity_Score"],
        reverse=True
    )

    return results


if __name__ == "__main__":

    alias_df = load_alias_dictionary()

    test_names = [
        "Heamoglobin",
        "Hemogobin",
        "Eosinophills",
        "Unknown Parameter"
    ]

    print("FUZZY MATCHING RESULTS")
    print("----------------------")

    for name in test_names:

        results = fuzzy_match(name, alias_df)

        print("\nInput:", name)

        if not results:
            print("No possible matches found.")
        else:
            for result in results:
                print(result)
