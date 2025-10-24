# pages/smart_health_diary.py
import streamlit as st
import json
from datetime import datetime
import os

st.set_page_config(page_title="Smart Health Diary 🩺", page_icon="📘")

st.title("📘 Smart Health Diary")
st.write("Record your daily health notes, symptoms, and improvements.")

DATA_FILE = "smart_diary.json"

# --- Load data from file ---
def load_diary():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

# --- Save data to file ---
def save_diary(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# Initialize session state
if "diary" not in st.session_state:
    st.session_state.diary = load_diary()

# --- Input form for new entry ---
st.subheader("Add a new diary entry")

title = st.text_input("Title", placeholder="E.g., Morning Health Update")
notes = st.text_area("Notes", placeholder="Describe your health, mood, symptoms, etc.")

if st.button("Save Entry"):
    if notes.strip():
        entry = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "title": title.strip() or "Untitled",
            "notes": notes.strip()
        }
        st.session_state.diary.append(entry)
        save_diary(st.session_state.diary)
        st.success("✅ Entry saved successfully!")
    else:
        st.warning("Please write something before saving.")

# --- Display saved entries ---
st.write("### 🗂 Your Diary Entries")

if st.session_state.diary:
    for i, entry in enumerate(reversed(st.session_state.diary)):
        with st.expander(f"{entry['date']} — {entry['title']}"):
            st.write(entry["notes"])
            if st.button(f"🗑 Delete Entry {i}", key=f"del_{i}"):
                index_to_delete = len(st.session_state.diary) - 1 - i
                del st.session_state.diary[index_to_delete]
                save_diary(st.session_state.diary)
                st.experimental_rerun()
else:
    st.info("No diary entries yet. Start by adding your first one above!")