import streamlit as st
import pandas as pd
from PyPDF2 import PdfReader

st.set_page_config(
    page_title="AI Resume Ranking System",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Ranking System")
st.write("Upload resumes and compare them with a Job Description.")

job_desc = st.text_area(
    "Enter Job Description",
    height=150
)

uploaded_files = st.file_uploader(
    "Upload Resumes",
    type=["pdf", "txt"],
    accept_multiple_files=True
)

def extract_text(file):
    if file.name.endswith(".pdf"):
        pdf = PdfReader(file)
        text = ""

        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted

        return text

    return file.read().decode("utf-8", errors="ignore")


def calculate_score(resume_text, job_text):
    resume_words = set(resume_text.lower().split())
    job_words = set(job_text.lower().split())

    if len(job_words) == 0:
        return 0

    matched = resume_words.intersection(job_words)

    score = (len(matched) / len(job_words)) * 100

    return round(score, 2), matched


if st.button("Rank Resumes"):

    if not job_desc:
        st.warning("Please enter Job Description")
        st.stop()

    if not uploaded_files:
        st.warning("Please upload resumes")
        st.stop()

    results = []

    for file in uploaded_files:

        resume_text = extract_text(file)

        score, matched_skills = calculate_score(
            resume_text,
            job_desc
        )

        results.append({
            "Resume": file.name,
            "Score": score,
            "Skills": ", ".join(matched_skills)
        })

    results = sorted(
        results,
        key=lambda x: x["Score"],
        reverse=True
    )

    st.subheader("🏆 Best Candidate")

    st.success(
        f"{results[0]['Resume']} - {results[0]['Score']}%"
    )

    st.subheader("📊 Ranking Table")

    df = pd.DataFrame(results)

    st.dataframe(df, use_container_width=True)

    st.subheader("📈 Resume Score Comparison")

    chart_df = df[["Resume", "Score"]]
    st.bar_chart(chart_df.set_index("Resume"))

    st.subheader("📋 Detailed Results")

    for i, row in enumerate(results, start=1):

        st.write(
            f"### {i}. {row['Resume']} ({row['Score']}%)"
        )

        st.progress(int(row["Score"]))

        st.write(
            f"**Matched Skills:** {row['Skills']}"
        )

        st.divider()