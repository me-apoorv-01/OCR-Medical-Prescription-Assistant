# # app.py
# """
# MediGuard-AI: OCR + Agentic AI Prescription Analyzer
# Using google-genai (Agentic AI) + Tesseract OCR + Streamlit
# """

# import io
# import json
# import pytesseract
# import cv2
# import numpy as np
# from PIL import Image

# # Set Tesseract path for macOS (update if needed)
# # pytesseract.pytesseract.tesseract_cmd = r"/opt/homebrew/bin/tesseract" 
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# import streamlit as st
# from google.genai import client   # NEW Agentic AI client

# # ===================== CONFIGURE GEMINI API KEY =====================

# GOOGLE_API_KEY = "AIzaSyALicC2ehU1G1yGWLwC0wK-sGtpPoY-Xsk"   # <-- replace with your actual key

# genai = client.Client(api_key=GOOGLE_API_KEY)

# MODEL = "gemini-2.0-flash"   # best for agents + fast

# # Helper function for all AI calls
# def call_gemini(prompt: str):
#     response = genai.models.generate_content(
#         model=MODEL,
#         contents=prompt
#     )
#     return response.text.strip()


# # ===================== OCR AGENT =====================

# def preprocess_image_for_ocr(pil_image: Image.Image) -> Image.Image:
#     img = np.array(pil_image)
#     gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

#     thresh = cv2.adaptiveThreshold(
#         gray, 255,
#         cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
#         cv2.THRESH_BINARY,
#         31, 8
#     )

#     h, w = thresh.shape
#     scale = 1.5
#     resized = cv2.resize(thresh, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_LINEAR)

#     return Image.fromarray(resized)

# def ocr_agent(pil_image: Image.Image) -> str:
#     processed = preprocess_image_for_ocr(pil_image)
#     text = pytesseract.image_to_string(processed)
#     return text.strip()


# # ===================== PARSING AGENT =====================

# def parsing_agent(raw_text: str):
#     prompt = f"""
# You are a medical prescription parsing agent.

# Extract structured JSON.

# RAW TEXT:
# \"\"\"{raw_text}\"\"\"

# Return JSON only:
# {{
#   "patient": {{
#     "name": null,
#     "age": null
#   }},
#   "doctor": {{
#     "name": null
#   }},
#   "medicines": [
#     {{
#       "name": "string",
#       "dosage": "string",
#       "frequency": "string",
#       "duration": "string",
#       "notes": "string or null"
#     }}
#   ]
# }}
# """

#     content = call_gemini(prompt)

#     # Try JSON load safely
#     try:
#         return json.loads(content)
#     except:
#         try:
#             fixed = content[content.find("{"):content.rfind("}")+1]
#             return json.loads(fixed)
#         except:
#             return None


# # ===================== DRUG INTERACTION AGENT =====================

# def interaction_agent(medicines, patient_profile):
#     prompt = f"""
# You are a clinical pharmacist AI.

# Given:
# MEDICINES:
# {json.dumps(medicines, indent=2)}

# PATIENT PROFILE:
# \"\"\"{patient_profile}\"\"\"

# Return:
# 1. Interaction risks
# 2. Contraindications
# 3. Overdose warnings
# 4. Simple language explanation
# 5. Safety recommendation
# """
#     return call_gemini(prompt)


# # ===================== DISEASE REASONING AGENT =====================

# def disease_reasoning_agent(medicines):
#     prompt = f"""
# You are a medical reasoning agent.

# Infer the MOST LIKELY conditions based only on medicine list.

# MEDICINES:
# {json.dumps(medicines, indent=2)}

# Return:
# 1. Possible diseases (with explanation)
# 2. Which medicine corresponds to which disease
# 3. Confidence (low/medium/high)
# """
#     return call_gemini(prompt)


# # ===================== ADVICE AGENT =====================

# def advice_agent(medicines, interactions, diseases, patient_profile):
#     prompt = f"""
# You are an AI medical explainer.

# Explain in SIMPLE language:
# - What each medicine does
# - When to take it
# - Food/lifestyle precautions
# - Common side effects
# - A final 5-bullet summary of full prescription

# MEDICINES:
# {json.dumps(medicines, indent=2)}

# INTERACTIONS:
# \"\"\"{interactions}\"\"\"

# DISEASE REASONING:
# \"\"\"{diseases}\"\"\"

# PATIENT PROFILE:
# \"\"\"{patient_profile}\"\"\"
# """
#     return call_gemini(prompt)


# # ===================== MAIN PIPELINE =====================

# def analyze_prescription(image, patient_profile):
#     raw = ocr_agent(image)
#     parsed = parsing_agent(raw)

#     if not parsed or "medicines" not in parsed:
#         return {
#             "raw_text": raw,
#             "parsed": parsed,
#             "interaction_summary": "Unable to extract medicines. Try a clearer image.",
#             "disease_summary": "Not enough data.",
#             "advice_summary": "Not available."
#         }

#     medicines = parsed["medicines"]

#     interactions = interaction_agent(medicines, patient_profile)
#     diseases = disease_reasoning_agent(medicines)
#     advice = advice_agent(medicines, interactions, diseases, patient_profile)

#     return {
#         "raw_text": raw,
#         "parsed": parsed,
#         "interaction_summary": interactions,
#         "disease_summary": diseases,
#         "advice_summary": advice
#     }


# # ===================== STREAMLIT UI =====================

# def main():
#     st.set_page_config(page_title="MediGuard-AI", page_icon="💊", layout="wide")

#     st.title("💊 MediGuard-AI — Prescription Analyzer")
#     st.write("OCR + Agentic AI powered medical understanding")

#     col1, col2 = st.columns(2)

#     with col1:
#         file = st.file_uploader("Upload Prescription (JPG/PNG)", type=["jpg", "jpeg", "png"])

#         st.subheader("Patient Profile")
#         age = st.text_input("Age")
#         weight = st.text_input("Weight (kg)")
#         history = st.text_area("Medical History (BP, diabetes, allergies...)")

#         patient_profile = f"Age: {age}, Weight: {weight}, History: {history}"

#         analyze = st.button("Analyze Prescription")

#     with col2:
#         if file:
#             img = Image.open(file).convert("RGB")
#             st.image(img, caption="Uploaded Image", use_column_width=True)

#     if analyze:
#         if not file:
#             st.error("Upload an image first!")
#             return

#         if GOOGLE_API_KEY == "YOUR_API_KEY_HERE":
#             st.error("Please paste your Gemini API key in the code.")
#             return

#         with st.spinner("Processing with OCR + AI..."):
#             img = Image.open(file).convert("RGB")
#             result = analyze_prescription(img, patient_profile)

#         st.success("Done!")

#         st.header("📄 Raw OCR Text")
#         st.code(result["raw_text"])

#         st.header("🧾 Parsed Prescription")
#         st.json(result["parsed"])

#         st.header("⚠️ Drug Interaction Analysis")
#         st.write(result["interaction_summary"])

#         st.header("🩺 Possible Conditions")
#         st.write(result["disease_summary"])

#         st.header("💡 Patient-Friendly Explanation & Advice")
#         st.write(result["advice_summary"])


# if __name__ == "__main__":
#     main()


# =======================================================================================

# app.py
"""
MediGuard-AI: OCR + Agentic AI Prescription Analyzer
Using google-generativeai + Tesseract OCR + Streamlit
"""

import io
import json
import pytesseract
import cv2
import numpy as np
from PIL import Image

# ▶ WINDOWS TESSERACT PATH (Correct!)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

import streamlit as st
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

# ===================== CONFIGURE GROQ =====================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("⚠️ GROQ_API_KEY not found in .env file!")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

MODEL = "llama-3.3-70b-versatile"   # free, fast, currently available


def call_gemini(prompt: str):
    """Wrapper to call Groq API (using Llama 3.3 model)"""
    message = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model=MODEL,
    )
    return message.choices[0].message.content.strip()


# ===================== OCR AGENT =====================

def preprocess_image_for_ocr(pil_image: Image.Image) -> Image.Image:
    img = np.array(pil_image)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    thresh = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31, 8
    )

    # Resize improves OCR accuracy
    h, w = thresh.shape
    resized = cv2.resize(thresh, (w * 2, h * 2))

    return Image.fromarray(resized)


def ocr_agent(pil_image: Image.Image) -> str:
    processed = preprocess_image_for_ocr(pil_image)
    text = pytesseract.image_to_string(processed)
    return text.strip()


# ===================== PARSING AGENT =====================

def parsing_agent(raw_text: str):
    prompt = f"""
You are a medical prescription parsing agent.

Extract structured JSON.

RAW TEXT:
\"\"\"{raw_text}\"\"\"


Return STRICT JSON ONLY:
{{
  "patient": {{
    "name": null,
    "age": null
  }},
  "doctor": {{
    "name": null
  }},
  "medicines": [
    {{
      "name": "string",
      "dosage": "string",
      "frequency": "string",
      "duration": "string",
      "notes": "string or null"
    }}
  ]
}}
"""

    content = call_gemini(prompt)

    # Try to load JSON safely
    try:
        return json.loads(content)
    except:
        try:
            fixed = content[content.find("{"):content.rfind("}")+1]
            return json.loads(fixed)
        except:
            return None


# ===================== DRUG INTERACTION AGENT =====================

def interaction_agent(medicines, patient_profile):
    prompt = f"""
You are a clinical pharmacist AI.

MEDICINES:
{json.dumps(medicines, indent=2)}

PATIENT PROFILE:
\"\"\"{patient_profile}\"\"\"


Return:
1. Interaction risks
2. Contraindications
3. Overdose warnings
4. Simple language explanation
5. Final summary
"""
    return call_gemini(prompt)


# ===================== DISEASE REASONING AGENT =====================

def disease_reasoning_agent(medicines):
    prompt = f"""
You are a medical reasoning agent.

Based only on the medicines, infer the MOST LIKELY medical conditions.

MEDICINES:
{json.dumps(medicines, indent=2)}


Return:
1. Possible diseases + explanation
2. Which medicine treats which condition
3. Confidence (low / medium / high)
"""
    return call_gemini(prompt)


# ===================== ADVICE AGENT =====================

def advice_agent(medicines, interactions, diseases, patient_profile):
    prompt = f"""
You are an AI medical explainer.

Provide simple patient-friendly explanation including:
- What each medicine does
- How and when to take it
- Food precautions
- Side effects
- Final 5-bullet summary

MEDICINES:
{json.dumps(medicines, indent=2)}

INTERACTIONS:
\"\"\"{interactions}\"\"\"

DISEASE REASONING:
\"\"\"{diseases}\"\"\"

PATIENT PROFILE:
\"\"\"{patient_profile}\"\"\"
"""
    return call_gemini(prompt)


# ===================== MAIN PIPELINE =====================

def analyze_prescription(image, patient_profile):
    raw = ocr_agent(image)
    parsed = parsing_agent(raw)

    if not parsed or "medicines" not in parsed:
        return {
            "raw_text": raw,
            "parsed": parsed,
            "interaction_summary": "❌ Unable to extract medicines. Upload a clearer image.",
            "disease_summary": "Not enough data.",
            "advice_summary": "Not available."
        }

    medicines = parsed["medicines"]

    interactions = interaction_agent(medicines, patient_profile)
    diseases = disease_reasoning_agent(medicines)
    advice = advice_agent(medicines, interactions, diseases, patient_profile)

    return {
        "raw_text": raw,
        "parsed": parsed,
        "interaction_summary": interactions,
        "disease_summary": diseases,
        "advice_summary": advice
    }


# ===================== STREAMLIT UI =====================

def main():
    st.set_page_config(page_title="MediGuard-AI", page_icon="💊", layout="wide")

    st.title("💊 MediGuard-AI — Prescription Analyzer")
    st.write("OCR + Agentic AI powered medical understanding")

    col1, col2 = st.columns(2)

    with col1:
        file = st.file_uploader("Upload Prescription (JPG/PNG)", type=["jpg", "jpeg", "png"])

        st.subheader("Patient Profile")
        age = st.text_input("Age")
        weight = st.text_input("Weight (kg)")
        history = st.text_area("Medical History (BP, diabetes, allergies...)")

        patient_profile = f"Age: {age}, Weight: {weight}, History: {history}"

        analyze = st.button("Analyze Prescription")

    with col2:
        if file:
            img = Image.open(file).convert("RGB")
            st.image(img, caption="Uploaded Image", use_column_width=True)

    if analyze:
        if not file:
            st.error("Upload an image first!")
            return

        with st.spinner("Processing with OCR + AI..."):
            img = Image.open(file).convert("RGB")
            result = analyze_prescription(img, patient_profile)

        st.success("Done! 🎉")

        st.header("📄 Raw OCR Text")
        st.code(result["raw_text"])

        st.header("🧾 Parsed Prescription")
        st.json(result["parsed"])

        st.header("⚠️ Drug Interaction Analysis")
        st.write(result["interaction_summary"])

        st.header("🩺 Possible Conditions")
        st.write(result["disease_summary"])

        st.header("💡 Patient-Friendly Explanation & Advice")
        st.write(result["advice_summary"])


if __name__ == "__main__":
    main()
