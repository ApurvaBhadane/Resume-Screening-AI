"""cli.py - Command-line version.
Usage: python cli.py sample_data/job_description.txt sample_data/resumes
"""
import os
import sys

from screener import extract_text, save_csv, screen


def main():
    if len(sys.argv) != 3:
        print("Usage: python cli.py <job_description.txt> <resumes_folder>")
        return
    jd_path, folder = sys.argv[1], sys.argv[2]
    jd = extract_text(jd_path)
    resumes = {f: extract_text(os.path.join(folder, f))
               for f in sorted(os.listdir(folder)) if f.lower().endswith((".pdf", ".txt"))}
    results = screen(resumes, jd)
    print(f"\n{'Rank':<5}{'Candidate':<28}{'Score':>7}  Matched skills")
    print("-" * 80)
    for c in results:
        print(f"{c['rank']:<5}{c['name']:<28}{c['score']:>6}%  {', '.join(c['matched_skills'][:5])}")
    save_csv(results, "outputs/ranking_report.csv")
    print("\nFull report saved to outputs/ranking_report.csv")


if __name__ == "__main__":
    main()
