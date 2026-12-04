# Resume vs. Job Description Matcher

A small Streamlit prototype that compares a PDF/TXT resume with a pasted job description. It runs locally without an LLM API key.

## Features
- PDF and TXT resume ingestion
- Friendly validation for empty, unsupported, malformed, password-protected, and image-only/scanned PDFs
- Explicit matched and missing skills
- Transparent score: `matched JD skills / detected JD skills * 100`
- Three screening questions based on missing skills, plus project/evidence validation when needed
- Five-line recruiter summary with TXT download
- Expandable audit view showing which skills were detected

## Run on Windows
1. Install Python 3.10 or newer.
2. Open PowerShell in this project folder.
3. (Recommended) Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Start the app:
   ```powershell
   streamlit run app.py
   ```
6. Open the local URL printed in the terminal (usually http://localhost:8501).

## How the solution was broken down
1. **Ingestion:** accept PDF/TXT and extract text; reject empty or unreadable input with a clear message.
2. **Skill extraction:** use a small editable taxonomy of canonical skills and aliases. Word boundaries reduce accidental partial matches.
3. **Comparison:** identify JD skills first, then compare each requirement against resume skills.
4. **Scoring:** give each detected JD skill equal weight. This keeps the score reproducible and explainable rather than presenting an opaque AI-generated number.
5. **Recruiter output:** show skill evidence, create focused screening prompts, and export a compact summary.

## Scoring transparency and limitations
The score is a **skill mention coverage score**, not a prediction of job performance or an overall candidate quality score. It does not assess years of experience, skill depth, recency, project ownership, education, or semantic equivalents unless an alias is configured. A resume can mention a skill without demonstrating competence. Recruiters should verify claims in interviews and should not use this prototype as an automated rejection tool.

The skill dictionary is in `app.py` under `SKILL_ALIASES`. Extend it for a specific role or domain. Scanned PDFs require OCR outside this v1; the app detects very short/no-text extraction and explains the issue rather than silently scoring an empty document.

## Test cases
Use `sample_resume.txt` and `sample_jd.txt` from the repository's root folder.
- Normal run: `sample_resume.txt` + sample JD. Expect a non-zero score, matched skills, and missing skills.
- Empty JD: click Analyze with no JD; expect validation message.
- Empty file: upload an empty TXT file; expect validation message.
- Scanned PDF: upload an image-only PDF; expect the OCR guidance message.
- Unsupported type: the uploader filters unsupported types; direct code validation also rejects them.
- JD with no recognizable skills: expect a prompt to include explicit skill names.

## What I would build next
- OCR for scanned resumes with Tesseract or a managed document parser
- Semantic skill mapping and evidence snippets using sentence embeddings
- Skill weighting by must-have/nice-to-have and proficiency/years evidence
- Editable skill taxonomy and recruiter-configurable role templates
- Unit tests, batch candidate comparison, and secure deployment with retention controls

## Privacy
The prototype processes files in the Streamlit session and does not call an external LLM/API. Avoid uploading sensitive candidate data to a public demo unless you have appropriate permission and retention controls.
