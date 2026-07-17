import streamlit as st
import tempfile
from utils.pdf_parser import extract_text_from_pdf, extract_text_from_docx
from utils.nlp_processor import preprocess_text, extract_skills
from utils.matcher import calculate_match_score, get_matched_skills, get_missing_skills, predict_role, get_top_keywords, _term_in_text
from utils.visualizer import plot_match_gauge, plot_skills_chart

# Page Setup
st.set_page_config(page_title="AI Resume Screening & Analysis", page_icon="🔍", layout="wide")

# Enhanced Custom UI Styling (CSS injection)
st.markdown("""
<style>
    /* Global Base */
    .stApp { background-color: #0f1319; color: #cbd5e1; font-family: 'Inter', sans-serif; }
    
    /* Global Text Settings Override */
    label, p, span, .stMarkdown p { color: #cbd5e1 !important; }
    
    /* Header Container */
    .header-container {
        padding: 1.5rem 0 2rem 0;
        border-bottom: 1px solid #1e293b;
        margin-bottom: 2rem;
    }
    .header-title {
        font-size: 2.2rem; font-weight: 800; tracking-tight; color: #ffffff !important;
        text-transform: uppercase; margin: 0;
    }
    .header-subtitle { color: #64748b !important; font-size: 0.95rem; margin-top: 0.25rem; }
    
    /* Dashboard Cards */
    .dashboard-card {
        background: #131923; border: 1px solid rgba(51, 65, 85, 0.5);
        border-radius: 12px; padding: 1.5rem; box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
        margin-bottom: 1.5rem;
    }
    .card-title {
        font-size: 0.75rem; font-weight: 700; tracking-wider; 
        color: #94a3b8 !important; text-transform: uppercase; margin-bottom: 1.25rem;
    }
    
    /* Metric Grid Widgets */
    .metric-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 1.25rem; }
    .metric-box {
        background: #0f1319; border: 1px solid #1e293b; border-radius: 8px;
        padding: 1rem; text-align: center;
    }
    .metric-num { font-size: 1.8rem; font-weight: 800; color: #ffffff; }
    .metric-lbl { font-size: 0.7rem; font-weight: 600; text-transform: uppercase; color: #64748b !important; margin-top: 0.25rem; }
    
    /* Predicted Role Special Banner */
    .role-banner {
        background: radial-gradient(circle at right top, rgba(16, 185, 129, 0.08), rgba(0,0,0,0));
        background-color: #131923; border: 1px solid rgba(51, 65, 85, 0.8);
        border-radius: 12px; padding: 1.5rem; position: relative; overflow: hidden;
    }
    .role-text { font-size: 2rem; font-weight: 900; color: #fbbf24 !important; letter-spacing: 0.05em; margin: 0.5rem 0; }
    
    /* Verdict Alerts */
    .verdict-badge {
        padding: 0.75rem 1rem; border-radius: 6px; font-size: 0.85rem; font-weight: 600;
        margin-bottom: 1.25rem; border: 1px solid transparent;
    }
    .verdict-pass { background: rgba(20, 83, 45, 0.25); color: #4ade80 !important; border-color: rgba(34, 197, 94, 0.3); }
    .verdict-fail { background: rgba(69, 10, 10, 0.25); color: #f87171 !important; border-color: rgba(239, 68, 68, 0.3); }
    
    /* Skill Badges */
    .skill-tag {
        display: inline-block; padding: 0.35rem 0.75rem; border-radius: 6px;
        font-size: 0.8rem; font-weight: 500; margin: 0.25rem; border: 1px solid transparent;
    }
    .tag-match { background: rgba(16, 185, 129, 0.1); color: #34d399 !important; border-color: rgba(16, 185, 129, 0.2); }
    .tag-missing { background: rgba(239, 68, 68, 0.1); color: #f87171 !important; border-color: rgba(239, 68, 68, 0.2); }

    /* Input Component Overrides */
    div[data-testid="stFileUploader"] {
        background: #0f1319/40; border: 2px dashed #334155; border-radius: 10px; padding: 1rem;
    }
    .stTextArea textarea {
        background: #0f1319 !important; border: 1px solid #334155 !important; color: #e2e8f0 !important; border-radius: 8px;
    }
    
    /* Primary Button Custom Design */
    div.stButton > button {
        background-color: #10b981 !important; color: #0f1319 !important;
        font-weight: 700 !important; border-radius: 8px !important; border: 1px solid #34d399 !important;
        padding: 0.6rem 2rem !important; transition: all 0.2s ease-in-out;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2);
    }
    div.stButton > button:hover {
        background-color: #34d399 !important; transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(16, 185, 129, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# Application Top Bar Logo Space
st.markdown("""
<div class="header-container">
    <h1 class="header-title">Resume Screening & Analysis</h1>
    <p class="header-subtitle">Upload applicant profiles to parse syntax structures, core competencies, and matching roles via NLP context validation.</p>
</div>
""", unsafe_allow_html=True)

# Sidebar Navigation Control Mimicry
with st.sidebar:
    st.markdown("### ⚙️ Screening Profile")
    match_threshold = st.slider("Target Suitability Threshold (%)", 30, 90, 60, 5)
    st.markdown("---")
    st.markdown("**Engine Specifications:**\n* Token Vectorizer: TF-IDF\n* Match Pipeline: Context Similarity + Explicit Keyword Mapping")

# Main Split Workspace Layout (5:7 ratio layout grid match)
col_left, col_right = st.columns([5, 7], gap="large")

with col_left:
    # Upload Portal Wrapper Container
    st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
    st.markdown('<h3 class="card-title">Upload & Process</h3>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Select Candidate Portfolio (PDF or DOCX)", type=["pdf", "docx"], label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Requirement Target Portal Wrapper
    st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
    st.markdown('<h3 class="card-title">Target Job Description</h3>', unsafe_allow_html=True)
    job_description = st.text_area("Paste Target Roles / Skills Description Matrix Here", height=220, label_visibility="collapsed", placeholder="Paste the target job requirements or responsibilities here...")
    st.markdown('</div>', unsafe_allow_html=True)

    # Process Trigger Block
    analyze_clicked = st.button("PROCESS RESUME", use_container_width=True)

with col_right:
    if analyze_clicked:
        if not uploaded_file:
            st.error("Missing Profile Action: Please drop or upload a viable applicant file to proceed.")
        elif not job_description.strip():
            st.error("Missing Target Vector: Please add requirement context inside the target description window.")
        else:
            with st.spinner("Executing structural telemetry extraction..."):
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

            # --- Results Workspace Right Column Dynamic Render ---
            
            # 1. Gauge & Numerical Metrics Flex block
            st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
            st.markdown(f'<h3 class="card-title">Analysis Results for Candidate</h3>', unsafe_allow_html=True)
            
            # High-level Badge Decision Notification
            if score >= match_threshold:
                st.markdown(f'<div class="verdict-badge verdict-pass">✅ STABLE MATCH — Candidate profile exceeds the target {match_threshold}% filter settings.</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="verdict-badge verdict-fail">⚠️ SHORTFALL WARNING — Performance constraints sit lower than target {match_threshold}% requirement settings.</div>', unsafe_allow_html=True)
                
            # Quick Stats Grid
            st.markdown(f"""
            <div class="metric-grid">
                <div class="metric-box"><div class="metric-num">{score:.0f}%</div><div class="metric-lbl">Suitability Index</div></div>
                <div class="metric-box"><div class="metric-num" style="color:#34d399">{len(matched)}</div><div class="metric-lbl">Skills Matched</div></div>
                <div class="metric-box"><div class="metric-num" style="color:#f87171">{len(missing)}</div><div class="metric-lbl">Skills Deficit</div></div>
            </div>
            """, unsafe_allow_html=True)
            
            # Plotly Radial Gauge Integration
            st.plotly_chart(plot_match_gauge(score), use_container_width=True, config={'displayModeBar': False})
            st.markdown('</div>', unsafe_allow_html=True)

            # 2. Predicted Job Role Layout Display Card 
            if predicted_role:
                st.markdown(f"""
                <div class="role-banner">
                    <h3 class="card-title" style="margin:0;">Predicted Job Role</h3>
                    <h2 class="role-text">{predicted_role.upper()}</h2>
                    <p style="margin:0; font-size:0.85rem; color:#94a3b8 !important;">
                        Based on structural competency mapping, this profile charts a <strong>{role_confidence}% skill correlation</strong> with core tasks inside this track field.
                    </p>
                </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)

            # 3. Bar Chart Matrix & Explicit Tag Displays
            st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
            st.markdown('<h3 class="card-title">Skill Match Breakdown</h3>', unsafe_allow_html=True)
            st.plotly_chart(plot_skills_chart(matched, missing), use_container_width=True, config={'displayModeBar': False})
            
            # Raw text inline tag listings
            t_col1, t_col2 = st.columns(2)
            with t_col1:
                st.markdown("<p style='font-size:0.8rem; font-weight:700; color:#94a3b8 !important; text-transform:uppercase;'>Verified Match Capabilities</p>", unsafe_allow_html=True)
                tags_m = " ".join([f'<span class="skill-tag tag-match">{s}</span>' for s in sorted(matched)]) or "<span style='color:#64748b; font-size:0.85rem;'>None Identified</span>"
                st.markdown(tags_m, unsafe_allow_html=True)
            with t_col2:
                st.markdown("<p style='font-size:0.8rem; font-weight:700; color:#94a3b8 !important; text-transform:uppercase;'>Identified Gap Requirements</p>", unsafe_allow_html=True)
                tags_ms = " ".join([f'<span class="skill-tag tag-missing">{s}</span>' for s in sorted(missing)]) or "<span style='color:#64748b; font-size:0.85rem;'>Zero Missing Requirements</span>"
                st.markdown(tags_ms, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    else:
        # Balanced Blank State Placeholder Panel
        st.markdown("""
        <div style="background: #131923; border: 1px dashed #334155; border-radius: 12px; height: 535px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 2rem;">
            <div style="background:#0f1319; width: 60px; height: 60px; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 1px solid #1e293b; margin-bottom: 1rem; color:#64748b; font-size: 1.5rem;">📊</div>
            <h3 style="font-size: 0.95rem; font-weight: 600; color: #94a3b8 !important; margin: 0;">Awaiting Workspace Diagnostics</h3>
            <p style="font-size: 0.8rem; color: #475569 !important; max-w: 320px; margin-top: 0.25rem; line-height: 1.4;">
                Provide a candidate source file and corresponding baseline target tracking context on the left interface pane to trigger pipeline telemetry.
            </p>
        </div>
        """, unsafe_allow_html=True)
            
