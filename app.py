
import re
from datetime import datetime

import streamlit as st
import fitz


st.set_page_config(
    page_title="Resume vs JD Matcher",
    page_icon="🎯",
    layout="wide"
)


# --------------------------------------------------
# 1. SKILL DICTIONARY
# --------------------------------------------------

SKILL_ALIASES = {
    "python": ["python"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "sql": ["sql", "mysql", "postgresql", "sqlite"],
    "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning"],
    "artificial intelligence": ["artificial intelligence", "ai"],
    "nlp": ["nlp", "natural language processing"],
    "generative ai": ["generative ai", "gen ai"],
    "llms": ["llm", "llms", "large language model", "large language models"],
    "rag": ["rag", "retrieval augmented generation"],
    "prompt engineering": ["prompt engineering", "prompt design"],
    "ai agents": ["ai agents", "ai agent", "agentic ai"],
    "langchain": ["langchain"],
    "faiss": ["faiss"],
    "tensorflow": ["tensorflow"],
    "keras": ["keras"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "pytorch": ["pytorch"],
    "react": ["react", "react.js", "reactjs"],
    "node.js": ["node.js", "nodejs"],
    "express.js": ["express.js", "express"],
    "mongodb": ["mongodb", "mongo db"],
    "rest apis": ["rest api", "rest apis", "restful api", "restful apis"],
    "fastapi": ["fastapi", "fast api"],
    "django": ["django"],
    "flask": ["flask"],
    "html": ["html"],
    "css": ["css"],
    "docker": ["docker"],
    "aws": ["aws", "amazon web services"],
    "git": ["git"],
    "github": ["github"],
    "communication": ["communication", "verbal communication"],
    "data analysis": ["data analysis", "data analytics"],
    "power bi": ["power bi"],
    "excel": ["excel", "microsoft excel"],
    "data structures": ["data structures", "dsa"],
    "oops": ["oops", "object oriented programming"]
}


# --------------------------------------------------
# 2. SCREENING QUESTION TEMPLATES
# --------------------------------------------------

QUESTION_TEMPLATES = {
    "python": "Can you walk me through a Python feature you built, including error handling and testing?",
    "sql": "How would you write a SQL query to join two tables, remove duplicates, and summarize results?",
    "machine learning": "Describe an ML project you worked on. How did you choose the model and evaluate its performance?",
    "rag": "How would you build a RAG pipeline, and how would you reduce incorrect or unsupported answers?",
    "llms": "Which LLM have you used, and how did you evaluate the quality and reliability of its outputs?",
    "react": "How do you manage component state and API loading/error states in a React application?",
    "rest apis": "Explain how you would design and validate a REST endpoint, including status codes and error responses.",
    "docker": "How would you package an application with Docker, and what belongs in your Dockerfile?",
    "aws": "Which AWS services have you used, and how would you deploy a small web application?",
    "nlp": "How would you preprocess text for an NLP task and decide whether the model is performing well?",
    "faiss": "What does FAISS index, and how would you choose a similarity metric for retrieval?",
    "langchain": "Where would you use LangChain in an LLM application, and what would you avoid abstracting away?",
    "tensorflow": "How would you train and validate a TensorFlow model while checking for overfitting?",
    "communication": "Tell me about a time you explained a technical issue to someone without a technical background."
}


# --------------------------------------------------
# 3. TEXT EXTRACTION FROM PDF / TXT
# --------------------------------------------------

def extract_resume(uploaded_file):

    if uploaded_file is None:
        raise ValueError("Please upload a resume.")

    raw = uploaded_file.getvalue()

    if not raw:
        raise ValueError("Uploaded file is empty.")

    filename = uploaded_file.name.lower()

    if filename.endswith(".txt"):

        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("latin-1", errors="replace")

    elif filename.endswith(".pdf"):

        try:
            doc = fitz.open(
                stream=raw,
                filetype="pdf"
            )

            if doc.is_encrypted:
                doc.close()
                raise ValueError("PDF is password protected.")

            text = "\n".join(
                page.get_text("text") for page in doc
            )

            doc.close()

        except ValueError:
            raise

        except Exception as exc:
            raise ValueError(f"Could not read PDF: {exc}")

    else:
        raise ValueError("Upload PDF or TXT files only.")

    if len(text.strip()) < 30:
        raise ValueError(
            "No readable text found. The PDF may be scanned or empty."
        )

    return text


# --------------------------------------------------
# 4. SKILL DETECTION
# --------------------------------------------------

def contains_skill(text, phrase):

    pattern = (
        r"(?<![a-zA-Z0-9])"
        + re.escape(phrase)
        + r"(?![a-zA-Z0-9])"
    )

    return re.search(
        pattern,
        text,
        re.IGNORECASE
    ) is not None


def detect_skills(text):

    text = text.lower()

    detected = []

    for skill, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            if contains_skill(text, alias):
                detected.append(skill)
                break

    return detected


# --------------------------------------------------
# 5. EXTRACT SKILLS FROM JOB DESCRIPTION
# --------------------------------------------------

def extract_jd_skills(jd_text):

    skills = detect_skills(jd_text)

    if not skills:
        raise ValueError(
            "No recognized skills found in the job description. "
            "Try pasting a more detailed JD."
        )

    return skills


# --------------------------------------------------
# 6. MATCH SCORE CALCULATION
# --------------------------------------------------

def score_match(required, resume_skills):

    matched = [
        skill for skill in required
        if skill in resume_skills
    ]

    missing = [
        skill for skill in required
        if skill not in resume_skills
    ]

    score = round(
        (len(matched) / len(required)) * 100
    ) if required else 0

    return score, matched, missing


# --------------------------------------------------
# 7. GENERATE SCREENING QUESTIONS
# --------------------------------------------------

def screening_questions(missing, resume_text):

    questions = []

    templates = {
        "python": "Can you walk me through a Python feature you built, including error handling and testing?",
        "sql": "How would you write a SQL query to join two tables, remove duplicates, and summarize results?",
        "machine learning": "Describe an ML project you worked on. How did you choose the model and evaluate its performance?",
        "rag": "How would you build a RAG pipeline, and how would you reduce incorrect or unsupported answers?",
        "llms": "Which LLM have you used, and how did you evaluate the quality and reliability of its outputs?",
        "react": "How do you manage component state and API loading/error states in a React application?",
        "rest apis": "Explain how you would design and validate a REST endpoint, including status codes and error responses.",
        "docker": "How would you package an application with Docker, and what belongs in your Dockerfile?",
        "aws": "Which AWS services have you used, and how would you deploy a small web application?",
        "nlp": "How would you preprocess text for an NLP task and decide whether the model is performing well?",
        "faiss": "What does FAISS index, and how would you choose a similarity metric for retrieval?",
        "langchain": "Where would you use LangChain in an LLM application, and what would you avoid abstracting away?",
        "tensorflow": "How would you train and validate a TensorFlow model while checking for overfitting?",
        "communication": "Tell me about a time you explained a technical issue to someone without a technical background."
    }

    for skill in missing:

        if skill in templates:
            questions.append(
                f"Gap — {skill}: {templates[skill]}"
            )

        else:
            questions.append(
                f"Gap — {skill}: Describe your practical experience "
                f"with {skill}. What have you built or used it for? "
                "Give a specific example."
            )

    # Project verification question

    if len(questions) < 3:

        if re.search(
            r"\b(project|built|developed|implemented)\b",
            resume_text,
            re.I
        ):

            questions.append(
                "Project validation: Choose one project from your resume. "
                "What was your individual contribution, the hardest "
                "technical decision, and the measurable outcome?"
            )

        else:

            questions.append(
                "Evidence check: Which project or practical exercise "
                "best demonstrates the skills listed on your resume? "
                "Walk me through your contribution."
            )

    # Problem-solving question

    if len(questions) < 3:

        questions.append(
            "Problem solving: Describe a technical problem you faced, "
            "how you investigated it, and how you verified the fix."
        )

    return questions[:3]


# --------------------------------------------------
# 8. RECRUITER SUMMARY
# --------------------------------------------------

def build_summary(
    filename,
    score,
    matched,
    missing,
    questions
):

    status = (
        "Strong alignment"
        if score >= 75
        else "Partial alignment"
        if score >= 45
        else "Low alignment"
    )

    return "\n".join([
        f"Candidate file: {filename}",
        f"JD skill match: {score}% ({status})",
        f"Matched skills: {', '.join(matched) if matched else 'None identified'}",
        f"Skill gaps: {', '.join(missing) if missing else 'None identified'}",
        f"Screening focus: {questions[0].split(': ', 1)[-1] if questions else 'Validate project experience.'}"
    ])


# --------------------------------------------------
# 9. STREAMLIT USER INTERFACE
# --------------------------------------------------

st.title("🎯 Resume vs. Job Description Matcher")

st.caption(
    "A transparent, no-API-key screening assistant. "
    "It compares detectable skills; it does not make hiring decisions."
)


with st.sidebar:

    st.header("How scoring works")

    st.write(
        "**Match score = matched JD skills ÷ "
        "all detected JD skills × 100.**"
    )

    st.write(
        "Each detected JD skill has equal weight. "
        "This version uses phrase matching against an "
        "editable skill dictionary, not semantic understanding."
    )

    st.info(
        "A skill is marked matched only when its name "
        "or a configured alias appears in the resume text."
    )

    st.caption(
        "Scanned PDFs need OCR before upload. "
        "The app does not silently invent extracted text."
    )


left, right = st.columns([1, 1])


with left:

    st.subheader("1. Candidate resume")

    resume_file = st.file_uploader(
        "Upload PDF or TXT",
        type=["pdf", "txt"]
    )


with right:

    st.subheader("2. Job description")

    jd_text = st.text_area(
        "Paste the full JD",
        height=230,
        placeholder=(
            "Paste responsibilities, required skills, "
            "and qualifications here..."
        )
    )


run = st.button(
    "Analyze match",
    type="primary",
    use_container_width=True
)


# --------------------------------------------------
# 10. ANALYSIS
# --------------------------------------------------

if run:

    try:

        if not jd_text.strip():
            raise ValueError(
                "Paste a job description before analyzing."
            )

        resume_text = extract_resume(resume_file)

        jd_skills = extract_jd_skills(jd_text)

        resume_skills = detect_skills(resume_text)

        score, matched, missing = score_match(
            jd_skills,
            resume_skills
        )

        questions = screening_questions(
            missing,
            resume_text
        )

        summary = build_summary(
            resume_file.name,
            score,
            matched,
            missing,
            questions
        )

        st.session_state["analysis"] = {
            "score": score,
            "matched": matched,
            "missing": missing,
            "questions": questions,
            "summary": summary,
            "jd_skills": jd_skills,
            "resume_skills": resume_skills
        }

    except ValueError as exc:

        st.error(str(exc))

    except Exception as exc:

        st.error(
            f"Unexpected issue while analyzing the files: {exc}"
        )


# --------------------------------------------------
# 11. DISPLAY RESULTS
# --------------------------------------------------

if "analysis" in st.session_state:

    data = st.session_state["analysis"]

    st.divider()

    st.subheader("3. Match results")

    a, b, c = st.columns(3)

    a.metric(
        "JD skill match",
        f"{data['score']}%"
    )

    b.metric(
        "Matched skills",
        len(data["matched"])
    )

    c.metric(
        "Missing skills",
        len(data["missing"])
    )

    st.progress(
        data["score"] / 100
    )

    if data["score"] >= 75:

        st.success(
            "Strong skills alignment — validate depth "
            "and project ownership in the interview."
        )

    elif data["score"] >= 45:

        st.warning(
            "Partial skills alignment — focus the screen "
            "on the gaps below."
        )

    else:

        st.error(
            "Low skills alignment — review the detected "
            "requirements and resume evidence."
        )


    # Matched and missing skills

    mcol, gcol = st.columns(2)

    with mcol:

        st.markdown("#### ✅ Matched skills")

        if data["matched"]:

            for skill in data["matched"]:
                st.write(f"• {skill}")

        else:

            st.write("No JD skills detected in the resume.")


    with gcol:

        st.markdown("#### ⚠️ Missing / gap skills")

        if data["missing"]:

            for skill in data["missing"]:
                st.write(f"• {skill}")

        else:

            st.write(
                "No gaps among the detected JD skills."
            )


    # Scoring details

    with st.expander(
        "Scoring details and detected skills"
    ):

        st.write(
            f"JD skills detected ({len(data['jd_skills'])}): "
            f"{', '.join(data['jd_skills'])}"
        )

        st.write(
            f"Resume skills detected ({len(data['resume_skills'])}): "
            f"{', '.join(data['resume_skills']) or 'None'}"
        )

        st.caption(
            "This is a keyword/alias baseline. It can miss synonyms, "
            "context, proficiency, and skills expressed only in "
            "images or diagrams."
        )


    # Screening questions

    st.subheader("4. Tailored screening questions")

    for i, question in enumerate(
        data["questions"],
        1
    ):

        st.write(f"**Q{i}.** {question}")


    # Recruiter summary

    st.subheader("5. Recruiter-ready summary")

    st.code(
        data["summary"],
        language=None
    )

    st.caption(
        "Use the copy icon on the code block, "
        "or download the text file below."
    )

    st.download_button(
        "⬇️ Download summary (.txt)",
        data=data["summary"],
        file_name="recruiter_match_summary.txt",
        mime="text/plain"
    )

    st.caption(
        f"Generated locally on "
        f"{datetime.now().strftime('%d %b %Y, %I:%M %p')}. "
        "Review before sharing; this is decision support, "
        "not a hiring recommendation."
    )
