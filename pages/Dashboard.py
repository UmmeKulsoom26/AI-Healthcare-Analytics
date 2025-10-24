# pages/Dashboard.py
import streamlit as st

def show():
    st.title("📊 Health Dashboard")
    st.write("Welcome to your personalized health analytics dashboard!")
    st.metric("Heart Rate", "76 bpm")
    st.metric("Body Temperature", "98.6°F")
    st.metric("Oxygen Level", "97%")
    st.success("✅ Your vitals look great today!")