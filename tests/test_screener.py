"""Run from project folder: python tests/test_screener.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from screener import extract_text, screen, extract_skills, extract_education, extract_experience_years

base = os.path.join(os.path.dirname(__file__), "..", "sample_data")
jd = extract_text(os.path.join(base, "job_description.txt"))
folder = os.path.join(base, "resumes")
resumes = {f: extract_text(os.path.join(folder, f)) for f in sorted(os.listdir(folder))}
results = screen(resumes, jd)

checks = []
checks.append(("PDF text is extracted", len(resumes["Sneha_Iyer.pdf"]) > 100))
checks.append(("java is not matched inside javascript", "java" not in extract_skills("I know javascript")))
checks.append(("c++ skill detected", "c++" in extract_skills("worked in C++ and Python")))
checks.append(("education detected", extract_education("B.Tech in CS, M.Tech AI") == ["M.Tech", "B.Tech"]))
checks.append(("experience years detected", extract_experience_years("has 4 years of experience") == 4.0))
checks.append(("mechanical engineer ranks below ML candidates", [c["name"] for c in results].index("Rohan Verma") > 2))
checks.append(("web developer ranks below top ML candidates", [c["name"] for c in results].index("Kabir Nair") >= 3))
checks.append(("top candidate is an ML profile", results[0]["name"] in ("Aarav Mehta", "Sneha Iyer", "Diya Sharma")))
checks.append(("scores sorted descending", all(results[i]["score"] >= results[i+1]["score"] for i in range(len(results)-1))))
checks.append(("empty input handled", screen({}, jd) == []))

for name, ok in checks:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
print(f"\nResult: {sum(ok for _, ok in checks)}/{len(checks)} passed")
