import streamlit as st
import tempfile
from utils.pdf_parser import extract_text_from_pdf, extract_text_from_docx
from utils.nlp_processor import preprocess_text, extract_skills
from utils.matcher import calculate_match_score, get_matched_skills, get_missing_skills, predict_role, get_top_keywords, _term_in_text
from utils.visualizer import plot_match_gauge, plot_skills_chart

st.set_page_config(page_title="Resume Screener", page_icon="🔍", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0f1117; color: #e2e8f0; }
    .main-header h1 {
        font-size: 2.6rem; font-weight: 700;
        background: linear-gradient(135deg, #6366f1, #8b5cf6, #a78bfa);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .main-header p { color: #94a3b8; }
    .metric-card {
        background: #1e2130; border: 1px solid #2d3148;
        border-radius: 12px; padding: 1.2rem; text-align: center;
    }
    .metric-value { font-size: 2.2rem; font-weight: 700; }
    .metric-label { font-size: 0.75rem; text-transform: uppercase; color: #64748b; }
    .skill-tag {
        display: inline-block; padding: 0.3rem 0.75rem; border-radius: 20px;
        font-size: 0.82rem; margin: 0.2rem;
    }
    .skill-match { background: #14532d; color: #86efac; }
    .skill-missing { background: #450a0a; color: #fca5a5; }
    .verdict { border-radius: 10px; padding: 1rem 1.4rem; margin: 1rem 0; font-weight: 600; }
    .stTextArea textarea {
        background: #12141f !important; border: 1px solid #2d3148 !important; color: #e2e8f0 !important;
    }
    div[data-testid="stFileUploader"] {
        background: #12141f; border: 2px dashed #3d3f6e; border-radius: 10px; padding: 0.5rem;
    }
    label, .stMarkdown p { color: #cbd5e1 !important; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
<h1>Resume Screener</h1>
<p>NLP-powered candidate matching — upload a resume, paste a job description, get instant insights</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### ⚙️ Settings")
    match_threshold = st.slider("Match threshold (%)", 30, 90, 60, 5)
    st.markdown("---")
    st.markdown("### How it works")
    st.markdown("1. Upload a PDF or DOCX resume\n2. Paste the job description\n3. Click Analyze")

col_left, col_right = st.columns(2)
with col_left:
    uploaded_file = st.file_uploader("Upload your resume (PDF or DOCX)", type=["pdf", "docx"])
with col_right:
    job_description = st.text_area("Paste the job description", height=160)

analyze_clicked = st.button("🔍 Analyze Resume", use_container_width=True)

if analyze_clicked:
    if not uploaded_file:
        st.error("Please upload a resume.")
    elif not job_description.strip():
        st.error("Please paste a job description.")
    else:
        with st.spinner("Analyzing resume..."):
            file_extension = uploaded_file.name.split(".")[-1].lower()

            with tempfile.NamedTemporaryFile(delete=False, suffix="." + file_extension) as tmp:
                tmp.write(uploaded_file.read())
                tmp_path = tmp.name

            if file_extension == "pdf":
                resume_text = extract_text_from_pdf(tmp_path)
            else:
                resume_text = extract_text_from_docx(tmp_path)

            resume_clean = preprocess_text(resume_text)
            jd_clean = preprocess_text(job_description)

            resume_skills = extract_skills(resume_text)
            jd_skills = extract_skills(job_description)

            score = calculate_match_score(resume_clean, jd_clean, resume_skills, jd_skills)

            if jd_skills:
                matched = get_matched_skills(resume_skills, jd_skills)
                missing = get_missing_skills(resume_skills, jd_skills)
            else:
                top_keywords = get_top_keywords(resume_clean, jd_clean)
                matched = {kw for kw in top_keywords if _term_in_text(kw, resume_clean)}
                missing = {kw for kw in top_keywords if not _term_in_text(kw, resume_clean)}

            predicted_role, role_confidence = predict_role(resume_skills)

        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{score:.0f}%</div><div class="metric-label">Match Score</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="metric-card"><div class="metric-value" style="color:#86efac">{len(matched)}</div><div class="metric-label">Skills Matched</div></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="metric-card"><div class="metric-value" style="color:#fca5a5">{len(missing)}</div><div class="metric-label">Skills Missing</div></div>', unsafe_allow_html=True)

        if predicted_role:
            st.markdown(f'<div class="verdict" style="background:#312e8133;color:#a78bfa">🎯 Predicted role based on resume: <strong>{predicted_role}</strong> ({role_confidence}% skill overlap)</div>', unsafe_allow_html=True)

        if score >= match_threshold:
            st.markdown(f'<div class="verdict" style="background:#14532d33;color:#86efac">✅ Strong match — exceeds the {match_threshold}% threshold.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="verdict" style="background:#450a0a33;color:#fca5a5">⚠️ Below the {match_threshold}% threshold — review missing skills.</div>', unsafe_allow_html=True)

        st.plotly_chart(plot_match_gauge(score), use_container_width=True)

        sk1, sk2 = st.columns(2)
        with sk1:
            st.markdown("**✅ Matched Skills**")
            tags = " ".join([f'<span class="skill-tag skill-match">{s}</span>' for s in sorted(matched)]) or "None"
            st.markdown(tags, unsafe_allow_html=True)
        with sk2:
            st.markdown("**❌ Missing Skills**")
            tags = " ".join([f'<span class="skill-tag skill-missing">{s}</span>' for s in sorted(missing)]) or "None"
            st.markdown(tags, unsafe_allow_html=True)

        st.plotly_chart(plot_skills_chart(matched, missing), use_container_width=True)