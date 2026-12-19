import pandas as pd
import re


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

    for i in range(len(lines)):

        parameter = lines[i]

        if parameter in parameter_names:

            value = None
            unit = None

            for j in range(i + 1, min(i + 6, len(lines))):

                current = lines[j]

                if current in parameter_names:
                    break

                if value is None:

                    cleaned = current.replace(",", "")

                    if re.fullmatch(r"\d+(\.\d+)?", cleaned):
                        value = float(cleaned)

                elif unit is None:

                    unit = current
                    break

            if value is not None and unit is not None:

                results.append({
                    "Parameter": parameter_names[parameter],
                    "Value": value,
                    "Unit": unit
                })

    df = pd.DataFrame(results)

    return df