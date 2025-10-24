import streamlit as st

def main(model):
    st.title("🩺 AI Symptom Analyzer")
    st.write("Describe your symptoms, and the AI will predict the **possible disease** and provide a brief explanation and advice.")

    symptoms = st.text_area("💬 Describe your symptoms (e.g., headache, fever, tiredness):")

    if st.button("Analyze Symptoms"):
        if symptoms.strip():
            with st.spinner("Analyzing your symptoms..."):
                try:
                    prompt = f"You are a medical AI. Based on the following symptoms, predict the most likely disease and explain it briefly:\n\n{symptoms}\n\nInclude: Disease name, short explanation, and recommended next step."
                    response = model.generate_content(prompt)
                    st.success("🧠 AI Prediction Result:")
                    st.write(response.text)
                except Exception as e:
                    st.error(f"⚠ Error analyzing symptoms: {e}")
        else:
            st.warning("Please describe your symptoms first.")
