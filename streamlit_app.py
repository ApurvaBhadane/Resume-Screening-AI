"""streamlit_app.py - Streamlit version of the Resume Screening AI.
Run locally:  streamlit run streamlit_app.py
"""
import os
import tempfile

import pandas as pd
import streamlit as st

from screener import extract_text, screen
from ui import CSS, HERO, card_html

st.set_page_config(page_title="Resume Screening AI", page_icon="📄", layout="wide")
st.markdown(CSS + HERO, unsafe_allow_html=True)

SAMPLE_JD = os.path.join(os.path.dirname(__file__), "sample_data", "job_description.txt")
default_jd = open(SAMPLE_JD, encoding="utf-8").read() if os.path.exists(SAMPLE_JD) else ""

jd = st.text_area("Job description", value="", height=220,
                  placeholder="Paste the job description here...")
files = st.file_uploader("Resumes (PDF or TXT)", type=["pdf", "txt"], accept_multiple_files=True)

if st.button("Rank Candidates", type="primary"):
    if not jd.strip():
        st.error("Please paste a job description.")
    elif not files:
        st.error("Please upload at least one resume.")
    else:
        resumes, skipped = {}, []
        with tempfile.TemporaryDirectory() as tmp:
            for f in files:
                path = os.path.join(tmp, os.path.basename(f.name))
                with open(path, "wb") as out:
                    out.write(f.getbuffer())
                try:
                    text = extract_text(path)
                except Exception:
                    text = ""
                if text.strip():
                    resumes[f.name] = text
                else:
                    skipped.append(f.name)
        if skipped:
            st.warning("Could not read: " + ", ".join(skipped))
        if resumes:
            results = screen(resumes, jd)
            st.subheader(f"Ranking ({len(results)} candidates)")
            table = pd.DataFrame([{
                "Rank": c["rank"], "Name": c["name"], "Score %": c["score"],
                "Text similarity": c["text_similarity"], "Skill match": c["skill_match"],
                "Experience (yrs)": c["experience_years"],
                "Education": ", ".join(c["education"]),
            } for c in results])
            st.dataframe(table, hide_index=True, use_container_width=True)
            st.bar_chart(table.set_index("Name")["Score %"])

            for c in results:
                st.markdown(card_html(c), unsafe_allow_html=True)

            csv_df = pd.DataFrame([{**c, "education": ", ".join(c["education"]),
                                    "matched_skills": ", ".join(c["matched_skills"]),
                                    "missing_skills": ", ".join(c["missing_skills"])} for c in results])
            st.download_button("Download CSV report", csv_df.to_csv(index=False),
                               "ranking_report.csv", "text/csv")
