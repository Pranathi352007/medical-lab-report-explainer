
from backend.reference_classification.reference_selector import (
    select_reference_range
)

test_cases = [
    {
        "parameter": "Hemoglobin",
        "sex": "Female",
        "age": 28,
        "unit": "g/dL",
        "lab_name": None
    },
    {
        "parameter": "RBC",
        "sex": "Female",
        "age": 28,
        "unit": "10^6/uL",
        "lab_name": None
    },
    {
        "parameter": "WBC",
        "sex": "Male",
        "age": 30,
        "unit": "per cumm",
        "lab_name": None
    },
    {
        "parameter": "Unknown Parameter",
        "sex": "Female",
        "age": 28,
        "unit": "unknown",
        "lab_name": None
    },
    {
        "parameter": "Hemoglobin",
        "sex": "Female",
        "age": 28,
        "unit": "g/dL",
        "lab_name": "Unknown Laboratory"
    },
    {
        "parameter": "RBC",
        "sex": "Male",
        "age": 30,
        "unit": "10^6/uL",
        "lab_name": None
    },
    {
        "parameter": "RBC",
        "sex": "Female",
        "age": 16,
        "unit": "10^6/uL",
        "lab_name": None
    },
    {
        "parameter": "RBC",
        "sex": "Female",
        "age": None,
        "unit": "10^6/uL",
        "lab_name": None
    },
    {
        "parameter": "RBC",
        "sex": "Female",
        "age": 28,
        "unit": "unknown",
        "lab_name": None
    },
    {
        "parameter": "RBC",
        "sex": "Unknown",
        "age": 28,
        "unit": "10^6/uL",
        "lab_name": None
    }

]

for test in test_cases:

    result = select_reference_range(**test)

    print("\n" + "=" * 50)
    print("Parameter:", test["parameter"])
    print("Sex:", test["sex"])
    print("Age:", test["age"])
    print("Selected result:")

    for key, value in result.items():
        print(f"{key}: {value}")
