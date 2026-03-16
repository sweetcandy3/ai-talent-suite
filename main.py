import streamlit as st
import pandas as pd
import os
from processor import process_resume
from visualizer import generate_skill_cloud, generate_radar_chart

st.set_page_config(page_title="Talent Scout Pro", layout="wide")
if 'results' not in st.session_state: st.session_state.results = []

with st.sidebar:
    st.header("📋 Setup")
    jd_input = st.text_area("Paste JD", height=250)
    if st.button("🧹 Clear All"):
        st.session_state.results = []
        st.rerun()

st.title("🛡️ Enterprise AI Talent Suite")
files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)

if st.button("🚀 Execute Screening") and jd_input and files:
    st.session_state.results = []
    for f in files:
        if not os.path.exists("uploads"): os.makedirs("uploads")
        path = os.path.join("uploads", f.name)
        with open(path, "wb") as file: file.write(f.getbuffer())
        
        out = process_resume(path, jd_input)
        out['name'] = f.name
        st.session_state.results.append(out)
        os.remove(path)

# --- RESULTS DISPLAY ---
if st.session_state.results:
    for row in st.session_state.results:
        st.divider()
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.metric(row['name'], f"{row.get('score', 0)}%")
            # Radar Chart call using the 'analysis' key
            if "analysis" in row:
                generate_radar_chart(row['analysis'], row['name'])
        
        with col2:
            st.success(f"**Key Strengths:**\n{row.get('pros', 'No data found')}")
            st.error(f"**Specific Gaps:**\n{row.get('gaps', 'No gaps found')}")
            
            st.write("📫 **Auto-Generated Feedback**")
            st.text_area("Email Content", row.get('email', ''), height=150, key=f"e_{row['name']}")
            
            with st.expander("🛠️ View Technical Interview Questions"):
                qs = row.get('questions', [])
                if isinstance(qs, list):
                    for q in qs: st.write(f"• {q}")
                else:
                    st.write(qs)