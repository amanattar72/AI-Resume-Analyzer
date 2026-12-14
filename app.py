import json
import os
from dotenv import load_dotenv
from ollama import Client

import streamlit as st
from docx import Document
from pypdf import PdfReader

load_dotenv()

MODEL = os.getenv("OLLAMA_API_MODEL", "llama3.2:3b")
BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

REPORT_SECTIONS = [
    ("strengths", "Strengths"),
    ("gaps", "Gaps"),
    ("missing_or_weak_skills", "Missing or Weak Skills"),
    ("improvement_suggestions", "Improvement Suggestions"),
    ("overall_summary", "Overall Summary")
]

def extract_resume_text(uploaded_file):
    file_name = uploaded_file.name.lower()
    if file_name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        return "\n".join(pages).strip()

    if file_name.endswith(".docx"):
        document = Document(uploaded_file)
        paragraphs = []
        for p in document.paragraphs:
            paragraphs.append(p.text)
        return "\n".join(paragraphs).strip()
        
    return ""

def analyze_resume(resume_text, job_description):
    client = Client(host=BASE_URL)
    instructions = """You compare resumes against job descriptions.

Return valid JSON only, using exactly these keys.
Every value must be a list of short strings.

{
  "candidate_skills": [],
  "candidate_experience": [],
  "candidate_qualifications": [],
  "required_skills": [],
  "preferred_skills": [],
  "matching_skills": [],
  "missing_skills": [],
  "gaps": []
}

Rules:
- Use only information present in the resume or job description.
- Never invent skills, employers, dates, or qualifications.
- missing_skills means a required or preferred skill is not
  mentioned in the resume.
- matching_skills must be supported by both texts.
- Leave lists empty when no relevant information is available.
- Return JSON only, without Markdown fences.
"""

    user_message = f"""Compare the following resume and job description.
Return JSON only.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""

    response = client.chat(
        model=MODEL,
        messages=[
            {"role":"system", "content": instructions},
            {"role":"user", "content": user_message}
        ],
        format="json",
        options={"temperature": 0},
    )
    return json.loads(response.message.content)

def generate_final_report(structured_analysis):
    client = Client(host=BASE_URL)
    instructions = """You write short, honest resume feedback for a candidate.

You receive JSON that was built from a resume and a job description.
Reply with JSON only, using exactly these keys. Every value is a string.

{
  "strengths": "",
  "gaps": "",
  "missing_or_weak_skills": "",
  "improvement_suggestions": "",
  "overall_summary": ""
}

Rules:
- Write the first four values as Markdown bullet lists, one point per line ("- point").
- Write "overall_summary" as one short paragraph.
- Never leave a value empty. If a section has nothing to report, say so in one bullet,
  such as "- Nothing further was identified from the provided resume."
- Put specific tools and technologies in "missing_or_weak_skills", and put experience,
  qualifications and responsibilities in "gaps", so the two do not repeat each other.
- Base everything on the JSON you are given, and do not invent anything new.
- Never use the words "lacks", "lacking", "no experience", "no exposure",
  "does not know" or "does not have" anywhere, including the overall summary.
  You only know what this one resume mentions, not what the candidate can really do.
  Write "Apache Airflow was not identified in the provided resume" and
  "The resume does not show the 3+ years of analytics experience the role asks for".
- Do not give a numeric score or a percentage.
"""

    # The output of the first call becomes the input of the second call.
    # The word "JSON" has to appear here too, for the same reason as above.
    user_message = f"""Turn this structured data into resume feedback and reply with JSON.

{json.dumps(structured_analysis, indent=2)}
"""
    response = client.chat(
        model=MODEL,
        messages=[
            {"role":"system", "content": instructions},
            {"role":"user", "content": user_message}
        ],
        format="json",
        options={"temperature": 0},
    )
    report = json.loads(response.message.content)

    for key, _ in REPORT_SECTIONS:
        value = report.get(key)
        if isinstance(value, list):
            value = "\n".join("- " + str(point) for point in value)
        report[key] = value or "Nothing was reported for this section."
    return report

def create_downloadable_report(final_report):
    lines = ["# Resume Analysis"]
    for key, heading in REPORT_SECTIONS:
        lines.append(f"## {heading}")
        lines.append(final_report[key])
    return "\n\n".join(lines)

def main():
    st.set_page_config(page_title="AI Resume Analyzer")
    st.title("AI Resume Analyzer")
    st.write("Upload your resume and paste a JOB Description to identify strengths."
             "gaps and improvement opportunities.")
    uploaded_file = st.file_uploader("Upload your resume.", type = ["pdf", "docx"])
    job_description = st.text_area("Paste the Job Description.", height=250)

    if st.button("Analyze Resume"):
        if uploaded_file is None:
            st.warning("Please upload your resume")
            st.stop()
        if not job_description.strip():
            st.warning("Please paste the Job Description.")
            st.stop()

        resume_text = extract_resume_text(uploaded_file)

        if not resume_text.strip():
            st.warning("No text could be read from your resume file, try different format.")
            st.stop()

        with st.spinner("Analyze your resume..."):
            try:
                structured_analysis = analyze_resume(resume_text, job_description)
                final_report = generate_final_report(structured_analysis)
            except Exception as error:
                st.error(f"The analysis failed: {error}")
                st.stop()
        st.session_state["final_report"] = final_report

    if "final_report" in st.session_state:
        final_report = st.session_state["final_report"]

        st.divider()
        st.subheader("Analysis Result")

        for key, heading in REPORT_SECTIONS:
            st.markdown("### " + heading)
            st.markdown(final_report[key])

        st.download_button("Download Report",
            data = create_downloadable_report(final_report),
            file_name = "resume_analysis.md")

if __name__ == "__main__":
    main()