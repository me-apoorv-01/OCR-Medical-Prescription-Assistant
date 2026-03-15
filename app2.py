import streamlit as st
from PIL import Image
from agent import process_prescription

st.set_page_config(page_title="Prescription to Explanation", layout="centered")

st.title("💊 OCR + AI Prescription Explanation System")

uploaded = st.file_uploader("Upload typed prescription image", type=["png", "jpg", "jpeg"])

if uploaded:
    img = Image.open(uploaded)
    st.image(img, caption="Uploaded Prescription", use_container_width=True)

    if st.button("Process Prescription"):
        st.info("Extracting text, detecting medicines, talking to Gemini...")

        result = process_prescription(img)

        st.subheader("📝 Extracted Text")
        st.code(result["raw_text"])

        st.subheader("💊 Medicine Breakdown")

        for med in result["meds"]:
            st.markdown(f"""
            ### **{med['name']}**
            **Dosage:** {med['dosage']}  
            **Frequency:** {med['frequency']}  
            **Drug Information:** {med.get('info', {}).get('use', 'Not in database')}  
            """)
            st.success(med["explanation"])
