
import pandas as pd


def classify_result(value, reference_range):

    # Check whether the reference range is available
    if reference_range is None:
        return "Not Assessed"

    lower_limit = reference_range.get("Lower_Limit")
    upper_limit = reference_range.get("Upper_Limit")

    # Check whether reference limits are available
    if lower_limit is None or upper_limit is None:
        return "Not Assessed"

    # Check whether the patient value is available
    if value is None or pd.isna(value):
        return "Not Assessed"

    try:
        value = float(value)
        lower_limit = float(lower_limit)
        upper_limit = float(upper_limit)

    except (ValueError, TypeError):
        return "Not Assessed"

    # Validate the reference range
    if lower_limit > upper_limit:
        return "Not Assessed"

    # Compare the patient value with the reference range
    if value < lower_limit:
        return "Low"

    elif value > upper_limit:
        return "High"

    else:
        return "Normal"


if __name__ == "__main__":

    reference_range = {
        "Lower_Limit": 3.8,
        "Upper_Limit": 5.8,
        "Unit": "10^6/uL"
    }

    test_values = [
        3.2,
        4.5,
        6.2,
        3.8,
        5.8
    ]

    print("RBC RESULT CLASSIFICATION")
    print("-------------------------")

    for value in test_values:

        result = classify_result(
            value,
            reference_range
        )

        print(f"Value: {value} -> {result}")
