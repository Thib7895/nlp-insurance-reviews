"""
app.py — NLP Insurance Intelligence main entry point.
"""

import streamlit as st
import os

from config import CSS
from loaders import load_artifacts, load_data, load_camembert, load_camembert_sent
from helpers import init_models

# ═══════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ═══════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="NLP Insurance Intelligence",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CSS, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
# LOAD .env FOR API KEYS (Groq etc.)
# ═══════════════════════════════════════════════════════════════════════
def load_env():
    """Load environment variables from .env file if it exists."""
    # Search relative to this file's directory (not cwd, which Streamlit may change)
    app_dir = os.path.dirname(os.path.abspath(__file__))
    search_paths = [
        os.path.join(app_dir, '.env'),      # same folder as app.py
        os.path.join(app_dir, '..', '.env'), # parent folder
        '.env',                               # current working directory
        os.path.expanduser('~/.env'),         # home directory
    ]
    for env_path in search_paths:
        if os.path.exists(env_path):
            with open(env_path, encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, val = line.split('=', 1)
                        os.environ[key.strip()] = val.strip().strip('"').strip("'")
            return

load_env()

# ═══════════════════════════════════════════════════════════════════════
# LOAD SHARED STATE
# ═══════════════════════════════════════════════════════════════════════
tfidf, lr_star, lr_cat, results = load_artifacts()
df = load_data()

init_models(tfidf=tfidf, lr_cat=lr_cat)

cam_model, cam_tokenizer, cam_device = load_camembert()
cam_sent_model, cam_sent_tokenizer, cam_sent_device = load_camembert_sent()

# ═══════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="padding:12px 0 24px 0;">
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:32px;height:32px;background:#006a61;border-radius:8px;
                 display:flex;align-items:center;justify-content:center;">
                <span style="color:#fff;font-weight:700;font-size:1rem;">◆</span>
            </div>
            <div>
                <div style="font-size:1.1rem;font-weight:700;color:#ffffff;
                     letter-spacing:-0.01em;">NLP Insurance Intelligence</div>
                <div style="font-size:0.625rem;font-weight:600;color:rgba(255,255,255,0.35);
                     text-transform:uppercase;letter-spacing:0.1em;">Insurance Intelligence</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div style="font-size:0.625rem;font-weight:700;text-transform:uppercase;'
        'letter-spacing:0.12em;color:rgba(255,255,255,0.35);margin:20px 0 8px 4px;">Navigation</div>',
        unsafe_allow_html=True)
    page = st.radio("nav", [
        "Prediction",
        "Dashboard",
        "Summary",
        "Explainability",
        "Semantic Search",
        "RAG",
        "QA",
    ], label_visibility="collapsed")



# ═══════════════════════════════════════════════════════════════════════
# PAGE ROUTING
# ═══════════════════════════════════════════════════════════════════════
ctx = dict(
    df=df, tfidf=tfidf, lr_star=lr_star, lr_cat=lr_cat,
    results=results,
    cam_model=cam_model, cam_tokenizer=cam_tokenizer, cam_device=cam_device,
    cam_sent_model=cam_sent_model, cam_sent_tokenizer=cam_sent_tokenizer,
    cam_sent_device=cam_sent_device,
)

if page == "Prediction":
    from views.prediction import render
    render(**ctx)
elif page == "Dashboard":
    from views.dashboard import render
    render(**ctx)
elif page == "Summary":
    from views.summary import render
    render(**ctx)
elif page == "Explainability":
    from views.explainability import render
    render(**ctx)
elif page == "Semantic Search":
    from views.semantic_search import render
    render(**ctx)
elif page == "RAG":
    from views.rag import render
    render(**ctx)
elif page == "QA":
    from views.qa import render
    render(**ctx)
