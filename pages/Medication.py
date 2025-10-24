import streamlit as st

def main():
    st.title("💊 Medication Tracker")
    st.write("Keep track of your ongoing medications, timings, and notes.")

    if "medications" not in st.session_state:
        st.session_state.medications = []

    name = st.text_input("Medicine Name")
    dosage = st.text_input("Dosage (e.g., 1 tablet)")
    time = st.time_input("Time to take medicine")
    notes = st.text_area("Additional Notes")

    if st.button("Add Medication"):
        if name.strip():
            st.session_state.medications.append({
                "name": name,
                "dosage": dosage,
                "time": str(time),
                "notes": notes
            })
            st.success(f"✅ Added {name} to your medication list!")
        else:
            st.warning("Please enter medicine name.")

    if st.session_state.medications:
        st.subheader("📋 Your Medication Schedule:")
        for i, med in enumerate(st.session_state.medications):
            st.markdown(f"**{i+1}. {med['name']}** – {med['dosage']} at ⏰ {med['time']} \n> {med['notes']}")
