import streamlit as st
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
from openai import OpenAI

# Initialize OpenAI
client = OpenAI(api_key="YOUR_API_KEY_HERE")

st.set_page_config(page_title="Report Analyzer 🧾", page_icon="📄")
st.title("📄 Medical Report Analyzer")
st.markdown("Upload your medical report and let AI explain it in simple words!")

# Upload report
uploaded_file = st.file_uploader("Upload a medical report (PDF or image):", type=["pdf", "png", "jpg", "jpeg"])

if uploaded_file:
    text = ""

    # PDF extraction
    if uploaded_file.type == "application/pdf":
        pdf = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        for page in pdf:
            text += page.get_text("text")

    # Image extraction
    else:
        image = Image.open(uploaded_file)
        # Optional: Uncomment below line if you installed Tesseract locally
        # pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        text = pytesseract.image_to_string(image)

    if text.strip():
        st.subheader("🧠 AI Interpretation")
        with st.spinner("Analyzing your report..."):
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful medical assistant."},
                    {"role": "user", "content": f"Explain this medical report in simple words:\n\n{text}"}
                ]
            )
            explanation = response.choices[0].message.content
            st.success("✅ Report analyzed successfully!")
            st.markdown(explanation)
    else:
        st.warning("Could not extract text from this file. Please upload a clear file.")
