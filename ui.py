"""ui.py - HTML/CSS helpers that give the Streamlit app the same look as the Flask page."""
from html import escape

CSS = """
<style>
  :root { --primary:#4f46e5; --good:#16a34a; --mid:#d97706; --bad:#dc2626; }
  .block-container { padding-top: 1rem; max-width: 920px; }
  .hero { background: linear-gradient(135deg,#4f46e5,#7c3aed); color:#fff; padding:36px 20px;
          border-radius:16px; text-align:center; margin-bottom:20px; }
  .hero h1 { margin:0 0 6px; font-size:32px; color:#fff; }
  .hero p { margin:0; opacity:.9; color:#fff; }
  .cand { background:#fff; border-radius:16px; padding:22px; margin-bottom:16px;
          box-shadow:0 6px 24px rgba(31,41,55,.08); border-left:6px solid var(--mid); color:#1f2937; }
  .cand.strong { border-left-color: var(--good); } .cand.weak { border-left-color: var(--bad); }
  .top { display:flex; justify-content:space-between; align-items:center; gap:12px; }
  .rank-badge { display:inline-block; background:var(--primary); color:#fff; border-radius:20px;
                padding:2px 12px; font-size:13px; font-weight:600; }
  .name { font-size:20px; font-weight:700; margin-top:6px; }
  .file { color:#6b7280; font-size:13px; }
  .score { text-align:center; min-width:100px; }
  .score b { font-size:30px; display:block; color:var(--mid); }
  .strong .score b { color:var(--good); } .weak .score b { color:var(--bad); }
  .score small { color:#6b7280; }
  .bar { height:10px; background:#e5e7eb; border-radius:6px; margin:14px 0; overflow:hidden; }
  .bar span { display:block; height:100%; background:var(--mid); border-radius:6px; }
  .strong .bar span { background:var(--good); } .weak .bar span { background:var(--bad); }
  .stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:10px; margin:12px 0; }
  .stat { background:#f9fafb; border-radius:10px; padding:10px 12px; font-size:13px; color:#6b7280; }
  .stat b { display:block; color:#1f2937; font-size:15px; margin-top:2px; }
  .tag { display:inline-block; padding:4px 11px; border-radius:14px; font-size:12px; font-weight:600; margin:3px 3px 0 0; }
  .ok { background:#dcfce7; color:#166534; } .miss { background:#fee2e2; color:#991b1b; }
  .summary { margin-top:12px; padding:12px; background:#f9fafb; border-radius:10px; font-size:14px; color:#374151; }
</style>
"""

HERO = """
<div class="hero"><h1>📄 Resume Screening AI</h1>
<p>Upload resumes, paste a job description and get a ranked shortlist in seconds.</p></div>
"""


def card_html(c: dict) -> str:
    """HTML for one candidate card. All user-derived text is escaped."""
    level = "strong" if c["score"] >= 60 else "weak" if c["score"] < 35 else ""
    label = "Strong match" if c["score"] >= 60 else "Weak match" if c["score"] < 35 else "Moderate match"
    tags = "".join(f'<span class="tag ok">✓ {escape(s)}</span>' for s in c["matched_skills"])
    tags += "".join(f'<span class="tag miss">✗ {escape(s)}</span>' for s in c["missing_skills"])
    email = f" · {escape(c['email'])}" if c["email"] else ""
    edu = escape(", ".join(c["education"])) or "Not found"
    return f"""
<div class="cand {level}">
  <div class="top">
    <div><span class="rank-badge">#{c['rank']}</span>
      <div class="name">{escape(c['name'])}</div>
      <div class="file">{escape(c['file'])}{email}</div></div>
    <div class="score"><b>{c['score']}%</b><small>{label}</small></div>
  </div>
  <div class="bar"><span style="width:{c['score']}%"></span></div>
  <div class="stats">
    <div class="stat">Education<b>{edu}</b></div>
    <div class="stat">Experience<b>{c['experience_years']:g} years</b></div>
    <div class="stat">Text similarity<b>{c['text_similarity']*100:.1f}%</b></div>
    <div class="stat">Skill match<b>{c['skill_match']*100:.1f}%</b></div>
  </div>
  <div>{tags}</div>
  <div class="summary">{escape(c['summary'])}</div>
</div>"""
