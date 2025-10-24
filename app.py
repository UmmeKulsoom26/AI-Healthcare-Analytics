import streamlit as st
from streamlit_option_menu import option_menu
import pyrebase
import google.generativeai as genai
import json
import os
from datetime import datetime, timedelta
import streamlit.components.v1 as components
from PIL import Image
import pytesseract
import fitz

# ================== PAGE CONFIG ==================
st.set_page_config(page_title="AI Healthcare System", page_icon="💊", layout="wide")

# Hide Streamlit default sidebar nav
st.markdown("""
    <style>
        [data-testid="stSidebarNav"] {display: none;}
    </style>
""", unsafe_allow_html=True)

# ================== FIREBASE CONFIG ==================
firebaseConfig = {
    "apiKey": "AIzaSyDqJNlncOUUb36CBz9chsXaZcdHZ2iJeus",
    "authDomain": "healthcare-analytics-831f2.firebaseapp.com",
    "databaseURL": "https://healthcare-analytics-831f2-default-rtdb.asia-southeast1.firebasedatabase.app",
    "projectId": "healthcare-analytics-831f2",
    "storageBucket": "healthcare-analytics-831f2.appspot.com",
    "messagingSenderId": "957965791123",
    "appId": "1:957965791123:web:9cce2547ac2708bc708266"
}
firebase = pyrebase.initialize_app(firebaseConfig)
auth = firebase.auth()

# ================== GEMINI CONFIG ==================
genai.configure(api_key="AIzaSyBQj1i8ub_4NI0cn4tUN2abFSG0Sh4GtpU")
model = genai.GenerativeModel("gemini-2.5-flash")

# ================== SESSION STATE ==================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "diary_entries" not in st.session_state:
    st.session_state.diary_entries = []
if "reminders" not in st.session_state:
    st.session_state.reminders = []

# ================== HELPER FUNCTIONS ==================
def get_user_file(email, prefix):
    """Create a user-specific filename (e.g., reminders_useratgmaildotcom.json)."""
    safe_email = email.replace("@", "at").replace(".", "dot")
    return f"{prefix}_{safe_email}.json"

def load_data(email, prefix):
    file = get_user_file(email, prefix)
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return []

def save_data(email, prefix, data):
    file = get_user_file(email, prefix)
    with open(file, "w") as f:
        json.dump(data, f, indent=2)

# ================== LOGIN / SIGNUP ==================
if not st.session_state.logged_in:
    st.title("💊 AI Healthcare System")

    menu = option_menu(None, ["Login", "Sign Up"], icons=["box-arrow-in-right", "person-plus"], orientation="horizontal")

    if menu == "Login":
        st.subheader("🔐 Login to Continue")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            try:
                auth.sign_in_with_email_and_password(email, password)
                st.session_state.logged_in = True
                st.session_state.user_email = email
                st.session_state.reminders = load_data(email, "reminders")
                st.session_state.diary_entries = load_data(email, "diary")
                st.success("✅ Login successful! Redirecting...")
                st.rerun()
            except Exception:
                st.error("❌ Invalid credentials, please try again.")

    elif menu == "Sign Up":
        st.subheader("🆕 Create a New Account")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.button("Sign Up"):
            try:
                auth.create_user_with_email_and_password(email, password)
                st.success("✅ Account created successfully! Please log in.")
            except Exception:
                st.error("⚠ Error creating account. Try again later.")

# ================== MAIN APP ==================
else:
    with st.sidebar:
        selected = option_menu(
            "Main Menu",
            [
                "Dashboard",
                "Symptom Analyzer",
                "Medication",
                "Reminders",
                "Smart Health Diary",
                "Report Analyzer",
                "Logout"
            ],
            icons=[
                "speedometer2",
                "heart-pulse",
                "capsule",
                "alarm",
                "journal-medical",
                "file-earmark-text",
                "box-arrow-right"
            ],
            default_index=0
        )

    # --- DASHBOARD ---
    if selected == "Dashboard":
        st.title("📊 Health Dashboard")
        st.write(f"Welcome, {st.session_state.user_email} 👋")
        st.info("Use the sidebar to access AI tools and health features.")

    # --- SYMPTOM ANALYZER ---
    elif selected == "Symptom Analyzer":
        st.title("🩺 Symptom Analyzer")
        symptoms = st.text_area("Describe your symptoms:")
        if st.button("Analyze Symptoms"):
            if symptoms.strip():
                with st.spinner("Analyzing..."):
                    try:
                        response = model.generate_content(
                            f"Analyze these symptoms medically and give possible causes and advice: {symptoms}"
                        )
                        st.success("✅ Analysis complete!")
                        st.write(response.text)
                    except Exception:
                        st.error("⚠ Error analyzing symptoms.")
            else:
                st.warning("Please enter symptoms to analyze.")

    # --- MEDICATION INFO ---
    elif selected == "Medication":
        st.title("💊 Medication Info")
        query = st.text_input("Enter medicine name:")
        if st.button("Get Info"):
            if query.strip():
                try:
                    response = model.generate_content(f"Explain about medicine {query} in detail.")
                    st.info(response.text)
                except Exception:
                    st.error("⚠ Error fetching medicine details.")
            else:
                st.warning("Please enter a medicine name.")

    # --- REMINDERS ---
    elif selected == "Reminders":
        st.title("🔔 Smart Reminders")
        st.write("Set reminders for your daily health tasks.")

        task = st.text_input("Reminder Message", placeholder="Take medicine")
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            hour = st.selectbox("Hour", [f"{i:02}" for i in range(1, 13)], index=7)
        with col2:
            minute = st.selectbox("Minute", [f"{i:02}" for i in range(0, 60, 1)], index=0)
        with col3:
            ampm = st.selectbox("AM/PM", ["AM", "PM"], index=1)

        if st.button("Add Reminder"):
            if not task.strip():
                st.warning("Enter a message.")
            else:
                h = int(hour) % 12 + (12 if ampm == "PM" else 0)
                t_str_24 = f"{h:02}:{int(minute):02}"
                new_r = {"task": task.strip(), "time24": t_str_24}
                st.session_state.reminders.append(new_r)
                save_data(st.session_state.user_email, "reminders", st.session_state.reminders)
                st.success(f"✅ Reminder added for {hour}:{minute} {ampm}")

        st.write("### 🧾 Your Reminders")
        if st.session_state.reminders:
            for i, r in enumerate(st.session_state.reminders):
                hh, mm = map(int, r["time24"].split(":"))
                dt = datetime.now().replace(hour=hh, minute=mm, second=0, microsecond=0)
                display = dt.strftime("%I:%M %p")
                colA, colB = st.columns([4, 1])
                with colA:
                    st.write(f"• {r['task']} at {display}")
                with colB:
                    if st.button("🗑", key=f"del_{i}"):
                        del st.session_state.reminders[i]
                        save_data(st.session_state.user_email, "reminders", st.session_state.reminders)
                        st.rerun()
        else:
            st.info("No reminders yet. Add one above!")

        # Schedule notifications
        js_items = []
        now = datetime.now()
        for r in st.session_state.reminders:
            hh, mm = map(int, r["time24"].split(":"))
            target = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            if target < now:
                target += timedelta(days=1)
            delay_ms = int((target - now).total_seconds() * 1000)
            safe_msg = r["task"].replace('"', "'")
            js_items.append({"delay": delay_ms, "msg": safe_msg})

        if js_items:
            js = """
            <script>
            function schedule(reminders){
              if(!("Notification" in window)) return;
              if(Notification.permission!=="granted"){Notification.requestPermission();}
              for(let i=0;i<reminders.length;i++){
                let r=reminders[i];
                setTimeout(function(){
                  if(Notification.permission==="granted"){
                    new Notification("⏰ Reminder",{body:r.msg});
                  }else{alert("Reminder: "+r.msg);}
                  var audio=new Audio("https://actions.google.com/sounds/v1/alarms/alarm_clock.ogg");
                  audio.play();
                }, r.delay);
              }
            }
            schedule(%s);
            </script>
            """ % json.dumps(js_items)
            components.html(js, height=0)

    # --- SMART HEALTH DIARY ---
    elif selected == "Smart Health Diary":
        st.title("📔 Smart Health Diary")
        st.write("Record your daily health, mood, and notes permanently.")

        st.subheader("📝 Add New Entry")
        with st.form("add_entry_form"):
            mood = st.selectbox("How are you feeling today?", ["😊 Good", "😐 Okay", "😔 Sad", "🤒 Sick", "😌 Relaxed"])
            health_notes = st.text_area("Describe your health or any symptoms today:")
            submit_entry = st.form_submit_button("Save Entry")

            if submit_entry:
                if health_notes.strip():
                    entry = {
                        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "mood": mood,
                        "notes": health_notes.strip()
                    }
                    st.session_state.diary_entries.append(entry)
                    save_data(st.session_state.user_email, "diary", st.session_state.diary_entries)
                    st.success("✅ Entry saved successfully!")
                else:
                    st.warning("Please write something about your health.")

        st.subheader("📅 Your Health Entries")
        if st.session_state.diary_entries:
            for i, e in enumerate(reversed(st.session_state.diary_entries)):
                st.markdown(f"🗓 Date: {e['date']} | Mood: {e['mood']}")
                st.info(e["notes"])
                if st.button(f"🗑 Delete Entry {i}", key=f"del_diary_{i}"):
                    index_to_delete = len(st.session_state.diary_entries) - 1 - i
                    del st.session_state.diary_entries[index_to_delete]
                    save_data(st.session_state.user_email, "diary", st.session_state.diary_entries)
                    st.rerun()
        else:
            st.info("No entries yet. Start by adding one above!")

        if st.session_state.diary_entries:
            st.subheader("🧠 AI Summary")
            if st.button("Generate Health Insights"):
                combined_text = "\n\n".join([f"{e['date']} - {e['mood']}: {e['notes']}" for e in st.session_state.diary_entries])
                with st.spinner("Analyzing your diary entries..."):
                    try:
                        response = model.generate_content(
                            f"Summarize these health diary notes, identify health patterns, and give advice:\n\n{combined_text}"
                        )
                        st.success("✅ Here’s your AI Health Summary:")
                        st.write(response.text)
                    except Exception:
                        st.error("⚠ Couldn't generate AI summary. Try again later.")

    # --- REPORT ANALYZER ---
    elif selected == "Report Analyzer":
        st.title("📄 Report Analyzer")
        uploaded_file = st.file_uploader("Upload a medical report (PDF or Image):", type=["pdf", "png", "jpg", "jpeg"])
        if uploaded_file:
            text = ""
            if uploaded_file.type == "application/pdf":
                pdf = fitz.open(stream=uploaded_file.read(), filetype="pdf")
                for page in pdf:
                    text += page.get_text("text")
            else:
                image = Image.open(uploaded_file)
                text = pytesseract.image_to_string(image)

            if text.strip():
                st.subheader("🧠 AI Explanation")
                with st.spinner("Analyzing your report..."):
                    try:
                        response = model.generate_content(f"Explain this medical report in simple terms:\n\n{text}")
                        st.success("✅ Analysis complete!")
                        st.write(response.text)
                    except Exception:
                        st.error("⚠ Error analyzing report.")
            else:
                st.warning("Couldn't extract text from the file.")

    # --- LOGOUT ---
    elif selected == "Logout":
        st.session_state.logged_in = False
        st.success("✅ Logged out successfully.")
        st.rerun()