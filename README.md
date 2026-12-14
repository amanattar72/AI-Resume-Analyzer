# AI Resume Analyzer

An AI-powered Resume Analyzer built using Python, Streamlit, and Ollama (Llama 3.2). The application compares a candidate's resume against a job description and generates structured feedback to identify strengths, skill gaps, missing skills, and improvement opportunities.

## Features

- **Resume Upload:** Upload resumes in PDF and DOCX formats.
- **Local AI Analysis:** Uses Ollama with the Llama 3.2 (3B) model.
- **Job Description Matching:** Compares candidate information with job requirements.
- **Skill Identification:** Identifies matching, missing, and preferred skills.
- **Gap Analysis:** Highlights differences between candidate qualifications and job requirements.
- **Improvement Suggestions:** Generates actionable recommendations for improving a resume.
- **Downloadable Report:** Export the final analysis as a Markdown file.
- **Privacy-focused Processing:** Uses a locally running Ollama model instead of a cloud-based AI API.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Ollama | Local AI model execution |
| Llama 3.2 (3B) | Resume analysis and feedback |
| PyPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| python-dotenv | Environment variable management |
| Requests | HTTP library |
| JSON | Structured AI responses |

## Project Structure

```text
AI-Resume-Analyzer/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Prerequisites

Before running this project, install:

1. Python 3.10 or above.
2. Ollama.
3. Git (optional, for GitHub upload).

## How to Use

1. Start the application.
2. Upload your resume in PDF or DOCX format.
3. Paste the relevant job description.
4. Click **Analyze Resume**.
5. Wait for the AI to process the information.
6. Review the generated analysis.
7. Download the report in Markdown format.

## Analysis Sections

The application generates five main feedback sections:

- **Strengths:** Skills and qualifications matching the job requirements.
- **Gaps:** Differences in experience, qualifications, and responsibilities.
- **Missing or Weak Skills:** Required or preferred technical skills not identified in the resume.
- **Improvement Suggestions:** Practical recommendations for improving the resume.
- **Overall Summary:** A concise summary of the candidate's alignment with the job description.
