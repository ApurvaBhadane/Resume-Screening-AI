"""
screener.py - Core engine of the Resume Screening AI.

Pipeline:
  resume (PDF/TXT) -> raw text -> NLP preprocessing -> skill / education /
  experience extraction -> TF-IDF vectors -> cosine similarity with the job
  description -> combined score -> ranking -> candidate summary report
"""
import csv
import os
import re

import pdfplumber
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------------------------------------------
# Step 4: domain skill keywords (extend this list for other domains)
# ---------------------------------------------------------------------------
SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "sql", "mysql",
    "postgresql", "mongodb", "html", "css", "react", "angular", "node.js",
    "flask", "django", "fastapi", "spring boot", "rest api", "graphql",
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
    "pandas", "numpy", "matplotlib", "data analysis", "data visualization",
    "power bi", "tableau", "excel", "statistics", "nltk", "spacy",
    "transformers", "llm", "langchain", "openai", "git", "github", "docker",
    "kubernetes", "aws", "azure", "gcp", "linux", "ci/cd", "jenkins",
    "agile", "scrum", "unit testing", "data structures", "algorithms",
    "oop", "api", "microservices", "devops", "communication", "teamwork",
    "problem solving", "leadership",
]

DEGREES = {
    "phd": "PhD", "doctorate": "PhD",
    "m.tech": "M.Tech", "mtech": "M.Tech", "master of technology": "M.Tech",
    "mca": "MCA", "master of computer applications": "MCA",
    "mba": "MBA", "m.sc": "M.Sc", "msc": "M.Sc", "master of science": "M.Sc",
    "b.tech": "B.Tech", "btech": "B.Tech", "b.e": "B.E", "bachelor of engineering": "B.E",
    "bachelor of technology": "B.Tech", "bca": "BCA",
    "bachelor of computer applications": "BCA", "b.sc": "B.Sc", "bsc": "B.Sc",
    "bachelor of science": "B.Sc", "diploma": "Diploma",
}


# ---------------------------------------------------------------------------
# Steps 1-2: read resumes
# ---------------------------------------------------------------------------
def extract_text(path: str) -> str:
    """Read raw text from a PDF (pdfplumber) or a plain text file."""
    if path.lower().endswith(".pdf"):
        with pdfplumber.open(path) as pdf:
            return "\n".join((page.extract_text() or "") for page in pdf.pages)
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


# ---------------------------------------------------------------------------
# Step 3: NLP preprocessing (tokenize, stop words, light lemmatization)
# ---------------------------------------------------------------------------
def _lemmatize(word: str) -> str:
    """Tiny rule-based lemmatizer (avoids needing NLTK data downloads)."""
    for suffix, repl in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)] + repl
    return word


def preprocess(text: str) -> str:
    """Lowercase -> tokenize -> remove stop words -> lemmatize."""
    tokens = re.findall(r"[a-z][a-z0-9+#.]*", text.lower())
    tokens = [t.strip(".") for t in tokens]
    tokens = [_lemmatize(t) for t in tokens if t and t not in ENGLISH_STOP_WORDS]
    return " ".join(tokens)


# ---------------------------------------------------------------------------
# Step 5: information extraction
# ---------------------------------------------------------------------------
def extract_skills(text: str) -> list:
    """Keyword matching with word boundaries (so 'java' does not match 'javascript')."""
    lowered = text.lower()
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9+#])" + re.escape(skill) + r"(?![a-z0-9+#])"
        if re.search(pattern, lowered):
            found.append(skill)
    return found


def extract_education(text: str) -> list:
    lowered = text.lower()
    found = []
    for key, label in DEGREES.items():
        if re.search(r"(?<![a-z])" + re.escape(key) + r"(?![a-z])", lowered) and label not in found:
            found.append(label)
    return found


def extract_experience_years(text: str) -> float:
    """Find 'X years' mentions; fall back to summing year ranges like 2019-2022."""
    mentions = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)", text.lower())
    if mentions:
        return max(float(m) for m in mentions)
    total = 0
    for start, end in re.findall(r"((?:19|20)\d{2})\s*[-–to]+\s*((?:19|20)\d{2}|present)", text.lower()):
        end_year = 2026 if end == "present" else int(end)
        total += max(0, end_year - int(start))
    return float(total)


def extract_name(text: str) -> str:
    """Assume the first non-empty line of a resume is the candidate's name."""
    for line in text.splitlines():
        if line.strip():
            return line.strip()[:60]
    return "Unknown"


def extract_email(text: str) -> str:
    m = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    return m.group(0) if m else ""


# ---------------------------------------------------------------------------
# Steps 6-9: scoring, ranking, summary
# ---------------------------------------------------------------------------
# Final score = TEXT_WEIGHT * TF-IDF cosine similarity + SKILL_WEIGHT * skill match
TEXT_WEIGHT = 0.5
SKILL_WEIGHT = 0.5


def screen(resumes: dict, job_description: str) -> list:
    """
    resumes: {filename: raw text}.  Returns candidate dicts sorted best-first.
    """
    if not resumes or not job_description.strip():
        return []

    names = list(resumes)
    docs = [preprocess(resumes[n]) for n in names]
    jd_doc = preprocess(job_description)

    # TF-IDF is fitted on JD + all resumes so rare, specific words carry more weight.
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    matrix = vectorizer.fit_transform([jd_doc] + docs)
    similarities = cosine_similarity(matrix[0:1], matrix[1:])[0]

    jd_skills = extract_skills(job_description)
    candidates = []
    for name, sim in zip(names, similarities):
        text = resumes[name]
        skills = extract_skills(text)
        matched = [s for s in jd_skills if s in skills]
        missing = [s for s in jd_skills if s not in skills]
        skill_score = len(matched) / len(jd_skills) if jd_skills else 0.0
        final = TEXT_WEIGHT * sim + SKILL_WEIGHT * skill_score
        candidates.append({
            "file": name,
            "name": extract_name(text),
            "email": extract_email(text),
            "skills": skills,
            "matched_skills": matched,
            "missing_skills": missing,
            "education": extract_education(text),
            "experience_years": extract_experience_years(text),
            "text_similarity": round(float(sim), 3),
            "skill_match": round(skill_score, 3),
            "score": round(final * 100, 1),
        })

    candidates.sort(key=lambda c: c["score"], reverse=True)
    for rank, c in enumerate(candidates, 1):
        c["rank"] = rank
        c["summary"] = build_summary(c)
    return candidates


def build_summary(c: dict) -> str:
    """Human-readable summary report for one candidate."""
    edu = ", ".join(c["education"]) or "not found"
    top = ", ".join(c["matched_skills"][:6]) or "none of the required skills"
    gap = ", ".join(c["missing_skills"][:5]) or "none"
    verdict = ("Strong match" if c["score"] >= 60 else
               "Moderate match" if c["score"] >= 35 else "Weak match")
    return (f"{verdict} ({c['score']}%). Education: {edu}. "
            f"Experience: {c['experience_years']:g} years. "
            f"Matching skills: {top}. Missing: {gap}.")


def save_csv(candidates: list, path: str):
    """Write the ranking report to CSV."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fields = ["rank", "name", "email", "score", "text_similarity", "skill_match",
              "experience_years", "education", "matched_skills", "missing_skills", "summary"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for c in candidates:
            row = {k: c[k] for k in fields}
            for k in ("education", "matched_skills", "missing_skills"):
                row[k] = ", ".join(row[k])
            writer.writerow(row)
