
import re
import unicodedata


def normalize_text(text):
    if text is None:
        return ""

    text = str(text)

    text = unicodedata.normalize("NFKC", text)

    text = text.lower().strip()

    text = re.sub(r"[^a-z0-9]+", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


if __name__ == "__main__":

    test_names = [
        "Hemoglobin",
        "HEMOGLOBIN",
        "H.B.",
        "RBC Count",
        "RBC-Count",
        " Haemoglobin "
    ]

    print("NORMALIZATION RESULTS")
    print("---------------------")

    for name in test_names:
        print(name, "->", normalize_text(name))
