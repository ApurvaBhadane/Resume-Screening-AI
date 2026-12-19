"""app.py - Flask web UI: upload resumes + paste a job description, see ranking."""
import os
import tempfile
import threading
import webbrowser

from flask import Flask, render_template, request, send_file

from screener import extract_text, save_csv, screen

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB upload limit
OUTPUT_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "ranking_report.csv")
ALLOWED = (".pdf", ".txt")


@app.route("/", methods=["GET", "POST"])
def index():
    error, results, jd = None, None, ""
    if request.method == "POST":
        jd = request.form.get("job_description", "").strip()
        files = [f for f in request.files.getlist("resumes") if f.filename]
        if not jd:
            error = "Please paste a job description."
        elif not files:
            error = "Please upload at least one resume (PDF or TXT)."
        else:
            resumes, skipped = {}, []
            with tempfile.TemporaryDirectory() as tmp:
                for f in files:
                    if not f.filename.lower().endswith(ALLOWED):
                        skipped.append(f.filename)
                        continue
                    path = os.path.join(tmp, os.path.basename(f.filename))
                    f.save(path)
                    try:
                        text = extract_text(path)
                        if text.strip():
                            resumes[f.filename] = text
                        else:
                            skipped.append(f.filename + " (no readable text)")
                    except Exception:
                        skipped.append(f.filename + " (could not be read)")
            if not resumes:
                error = "No readable resumes found. Skipped: " + ", ".join(skipped)
            else:
                results = screen(resumes, jd)
                save_csv(results, OUTPUT_CSV)
                if skipped:
                    error = "Skipped: " + ", ".join(skipped)
    return render_template("index.html", results=results, error=error, jd=jd)


@app.route("/download")
def download():
    if not os.path.exists(OUTPUT_CSV):
        return "No report yet. Run a screening first.", 404
    return send_file(OUTPUT_CSV, as_attachment=True, download_name="ranking_report.csv")


if __name__ == "__main__":
    threading.Timer(1, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    app.run(debug=True, use_reloader=False)
