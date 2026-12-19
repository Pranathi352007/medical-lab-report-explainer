import fitz
def read(path):
    doc=fitz.open(path)
    extracted_text=""
    for page in doc:
        extracted_text+=page.get_text()+"\n"
    doc.close()
    return extracted_text