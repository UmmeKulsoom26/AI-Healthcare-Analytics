import streamlit as st
from datetime import datetime, timedelta
import json
import streamlit.components.v1 as components
import time

st.set_page_config(page_title="Reminders ⏰", page_icon="🔔")
st.title("🔔 Smart Reminders")

firebase = st.session_state.get("firebase")
db = firebase.database() if firebase else None
user_email = st.session_state.get("user_email")

if "reminders" not in st.session_state:
    st.session_state.reminders = []

# ---------- LOAD REMINDERS FROM FIREBASE ----------
if db and user_email and not st.session_state.reminders:
    try:
        data = db.child("reminders").child(user_email.replace(".", "_")).get()
        if data.val():
            st.session_state.reminders = list(data.val().values())
    except Exception:
        st.warning("⚠ Could not load reminders from database.")

# ---------- ADD NEW REMINDER ----------
task = st.text_input("Reminder message", placeholder="Take medicine")
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    hour = st.selectbox("Hour", [f"{i:02}" for i in range(1, 13)], index=7)
with col2:
    minute = st.selectbox("Minute", [f"{i:02}" for i in range(0, 60, 5)], index=0)
with col3:
    ampm = st.selectbox("AM/PM", ["AM", "PM"], index=1)

if st.button("Add Reminder"):
    if not task.strip():
        st.warning("Enter a message.")
    else:
        h = int(hour) % 12 + (12 if ampm == "PM" else 0)
        t_str_24 = f"{h:02}:{int(minute):02}"
        reminder = {"task": task.strip(), "time24": t_str_24}

        st.session_state.reminders.append(reminder)
        st.success(f"✅ Reminder set for {hour}:{minute} {ampm}")

        # Save to Firebase
        if db and user_email:
            try:
                db.child("reminders").child(user_email.replace(".", "_")).push(reminder)
            except Exception:
                st.warning("⚠ Could not save to database.")

# ---------- DISPLAY REMINDERS ----------
if st.session_state.reminders:
    st.write("### 📋 Your Reminders")
    for i, r in enumerate(st.session_state.reminders):
        hh, mm = map(int, r["time24"].split(":"))
        dt = datetime.now().replace(hour=hh, minute=mm, second=0, microsecond=0)
        display = dt.strftime("%I:%M %p")

        col1, col2 = st.columns([4, 1])
        with col1:
            st.write(f"• {r['task']} at {display}")
        with col2:
            if st.button("🗑 Delete", key=f"del{i}"):
                st.session_state.reminders.pop(i)
                st.experimental_rerun()

                # Remove from Firebase
                if db and user_email:
                    try:
                        data = db.child("reminders").child(user_email.replace(".", "_")).get()
                        if data.val():
                            for key, value in data.val().items():
                                if value == r:
                                    db.child("reminders").child(user_email.replace(".", "_")).child(key).remove()
                    except Exception:
                        st.warning("⚠ Could not delete from database.")

else:
    st.info("No reminders yet. Add one above!")

# ---------- LOCAL NOTIFICATIONS ----------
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
    function schedule(reminders) {
      if (!("Notification" in window)) { return; }
      if (Notification.permission !== "granted") {
        Notification.requestPermission();
      }
      for (let i=0;i<reminders.length;i++){
        let r = reminders[i];
        setTimeout(function(){
          if (Notification.permission === "granted") {
            new Notification("⏰ Reminder", { body: r.msg });
          } else {
            alert("Reminder: " + r.msg);
          }
          var audio = new Audio("https://actions.google.com/sounds/v1/alarms/alarm_clock.ogg");
          audio.play();
        }, r.delay);
      }
    }
    schedule(%s);
    </script>
    """ % json.dumps(js_items)
    components.html(js, height=0)