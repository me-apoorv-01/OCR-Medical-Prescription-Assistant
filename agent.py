from ocr import extract_text
from parser import extract_medicine_lines, parse_medicine, load_drug_db, validate_meds
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def explain_with_gemini(parsed_meds):
    model = genai.GenerativeModel("gemini-2.5-pro")
    explanations = []

    for med in parsed_meds:
        name = med["name"]
        dose = med["dosage"]
        freq = med["frequency"]

        prompt = f"""
        Explain the medicine below in simple language for patients:

        Name: {name}
        Dosage: {dose}
        Frequency: {freq}

        Give a 3-4 line explanation.
        """

        try:
            response = model.generate_content(prompt)
            med["explanation"] = response.text
        except:
            med["explanation"] = "LLM error."

        explanations.append(med)

    return explanations

def process_prescription(image):
    text = extract_text(image)
    med_lines = extract_medicine_lines(text)

    parsed = [parse_medicine(line) for line in med_lines]

    db = load_drug_db()

    validated = validate_meds(parsed, db)

    final_output = explain_with_gemini(validated)

    return {
        "raw_text": text,
        "meds": final_output
    }
