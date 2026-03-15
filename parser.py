import re
import json

def load_drug_db(path="meds_db.json"):
    with open(path, "r") as f:
        return json.load(f)

def extract_medicine_lines(text):
    lines = text.splitlines()
    meds = []

    for line in lines:
        if any(x in line.lower() for x in ["mg", "tablet", "cap", "tab", "ml", "tsp", "bd", "od", "daily"]):
            meds.append(line.strip())

    return meds

def parse_medicine(line):
    name = re.split(r"[\d-]", line)[0].strip()
    dose = re.search(r"\d+\s?(mg|ml|tablet|tab|cap)", line.lower())
    freq = re.search(r"(od|bd|tds|q6h|once daily|twice daily)", line.lower())

    return {
        "raw": line,
        "name": name,
        "dosage": dose.group(0) if dose else "Not Found",
        "frequency": freq.group(0) if freq else "Not Found"
    }

def validate_meds(parsed_list, db):
    for med in parsed_list:
        key = med["name"].lower()

        for real, data in db.items():
            if key in real.lower() or key in " ".join(data.get("aliases", [])):
                med["info"] = data
                break

    return parsed_list
