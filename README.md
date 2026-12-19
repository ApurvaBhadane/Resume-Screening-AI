# Resume Screening AI (Task 2)

Parses resumes (PDF or text), extracts skills, education and experience, compares each
resume to a job description and ranks the candidates with a score and a summary report.

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## Run
- Web UI (opens the browser automatically): `python app.py`  (or double-click `run.bat` on Windows)
- Command line: `python cli.py sample_data/job_description.txt sample_data/resumes`
- Tests: `python tests/test_screener.py`

In the web UI paste a job description, select several resumes (PDF/TXT) and click **Rank candidates**.
Use **Download CSV report** to save the ranking (also written to `outputs/ranking_report.csv`).

## Project structure
```
screener.py          engine: text extraction, NLP, skill extraction, scoring, ranking, CSV
app.py               Flask web UI
cli.py               command-line interface
templates/index.html UI
sample_data/         job_description.txt + 5 sample resumes (2 PDF, 3 TXT)
tests/               10 automated checks
outputs/             ranking_report.csv
```

## How the scoring algorithm works
1. **Text extraction**: `pdfplumber` for PDFs, normal file reading for TXT.
2. **Preprocessing**: lowercase, tokenize, remove English stop words, simple rule-based lemmatization
   (e.g. "building" becomes "build").
3. **Text similarity (50%)**: the job description and all resumes are converted to TF-IDF vectors
   (words and word pairs). Cosine similarity measures how close each resume is to the job description.
   TF-IDF gives more weight to distinctive words (e.g. "spacy") than common ones.
4. **Skill match (50%)**: skills are found by keyword matching against a list of ~70 skills, using word
   boundaries so "java" does not match "javascript". Skill match = skills required by the job
   description that the resume has, divided by all skills the job description requires.
5. **Final score** = 0.5 x text similarity + 0.5 x skill match, shown as a percentage.
   Candidates are sorted high to low. Weights are constants at the top of the scoring section in `screener.py`.
6. **Summary report**: name, email, education, years of experience, matched and missing skills, a
   verdict (Strong 60+, Moderate 35-59, Weak below 35) and the score breakdown.

## Extraction rules
- **Name**: first non-empty line of the resume.
- **Education**: degree keywords (B.Tech, M.Tech, BCA, MCA, MBA, PhD and others).
- **Experience**: the largest "N years" mention, otherwise the sum of year ranges such as 2021-2024.

## Limitations
- Scanned (image-only) PDFs have no text, so they are reported as unreadable (OCR is not included).
- Skills outside the keyword list are not detected; add them to `SKILLS` in `screener.py`.
- The name rule assumes the name is on the first line.
- The scoring is keyword and statistics based, so it does not understand meaning like a language model would.

## Streamlit version and deployment
Run locally: `streamlit run streamlit_app.py`

Deploy on Streamlit Community Cloud (free):
1. Create a GitHub repository and upload this folder (keep `streamlit_app.py` and `requirements.txt` at the top level).
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app**, pick the repository and branch, and set the main file to `streamlit_app.py`.
4. Click **Deploy**. After a few minutes you get a public URL like `https://your-app-name.streamlit.app`.
