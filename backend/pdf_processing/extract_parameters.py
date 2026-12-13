
import pandas as pd


def extract_cbc_parameters(extracted_text):

    lines = [
        line.strip()
        for line in extracted_text.split("\n")
        if line.strip()
    ]

    parameter_names = {
        "Hemoglobin (Hb)": "Hemoglobin",
        "RBC Count": "RBC",
        "Hematocrit (HCT)": "HCT",
        "MCV": "MCV",
        "MCH": "MCH",
        "MCHC": "MCHC",
        "RDW-CV": "RDW-CV",
        "Total WBC Count": "WBC",
        "Neutrophils": "Neutrophils",
        "Lymphocytes": "Lymphocytes",
        "Monocytes": "Monocytes",
        "Eosinophils": "Eosinophils",
        "Basophils": "Basophils",
        "Platelet Count": "Platelet Count",
        "MPV": "MPV"
    }

    results = []

    for i in range(len(lines) - 2):

        parameter = lines[i]

        if parameter in parameter_names:

            value = lines[i + 1].replace(",", "")
            unit = lines[i + 2]

            try:
                value = float(value)

                results.append({
                    "Parameter": parameter_names[parameter],
                    "Value": value,
                    "Unit": unit
                })

            except ValueError:
                print("Could not extract value for:", parameter)

    df = pd.DataFrame(results)

    return df
