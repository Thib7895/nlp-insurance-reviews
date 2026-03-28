"""
config.py — Application-wide constants and CSS theme.
"""

ARTIFACTS_DIR = './streamlit_artifacts'

STOPWORDS = {
    'assurance','assurances','assureur','assureurs','contrat','client','clients',
    'plus','très','bien','tout','après',"j'ai",'je','il','elle','ils','elles',
    'le','la','les','de','du','des','un','une','et','en','que','qui','est','pour',
    'pas','ne','au','ce','se','son','sur','avec','par','mon','ma','mes','insurance','insurer'
}

CATEGORIES = [
    'Pricing and cost',
    'Coverage and benefits',
    'Customer service and support',
    'Claims processing',
    'Cancellation and termination',
    'Enrollment and subscription',
    'Reimbursement and refund',
    'Communication and transparency',
]


# ═══════════════════════════════════════════════════════════════════════
# CSS THEME
# ═══════════════════════════════════════════════════════════════════════

CSS = """
<style>
/* ═══════════════════════════════════════════════════════════════════
   NLP Insurance Intelligence — "The Digital Curator" Design System
   Inter · Deep Navy · Tonal Layering · No-Line Rule
   ═══════════════════════════════════════════════════════════════════ */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Foundations ────────────────────────────────────────────────── */
:root {
    --surface:                  #f7f9fb;
    --surface-container-low:    #f2f4f6;
    --surface-container:        #eceef0;
    --surface-container-high:   #e6e8ea;
    --surface-card:             #ffffff;
    --on-surface:               #191c1e;
    --on-surface-variant:       #43474e;
    --outline:                  #76777d;
    --outline-variant:          rgba(198, 198, 205, 0.15);

    --primary-container:        #131b2e;
    --on-primary:               #ffffff;
    --secondary:                #006a61;
    --secondary-dim:            #6bd8cb;
    --secondary-container:      #86f2e4;
    --tertiary:                 #c8694b;
    --tertiary-fixed:           #ffdbd0;
    --error:                    #ba1a1a;
    --error-container:          #ffdad6;

    --ambient-shadow:           0 12px 32px -4px rgba(25, 28, 30, 0.06);
    --ambient-shadow-hover:     0 16px 40px -4px rgba(25, 28, 30, 0.10);
    --radius-default:           8px;
    --radius-lg:                16px;
    --radius-full:              9999px;
}

.stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--surface) !important;
    color: var(--on-surface);
}

/* ── Chrome cleanup ────────────────────────────────────────────── */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
.stDeployButton { display: none; }
header[data-testid="stHeader"] { background: transparent; backdrop-filter: none; }
/* Hide Streamlit's auto-detected page navigation */
[data-testid="stSidebarNav"] { display: none !important; }
nav[data-testid="stSidebarNav"] { display: none !important; }
section[data-testid="stSidebarNav"] { display: none !important; }
ul[data-testid="stSidebarNavItems"] { display: none !important; }

/* ── Sidebar — Deep Navy Anchor ────────────────────────────────── */
[data-testid="stSidebar"] {
    background: var(--primary-container);
    border-right: none;
}
[data-testid="stSidebar"] * {
    color: rgba(255, 255, 255, 0.72) !important;
}
[data-testid="stSidebar"] .stRadio > label {
    color: rgba(255, 255, 255, 0.40) !important;
    font-size: 0.6875rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-weight: 600;
}
[data-testid="stSidebar"] .stRadio > div > label {
    background: transparent;
    border-radius: var(--radius-default);
    padding: 11px 16px 11px 42px !important;
    margin: 1px 0;
    transition: all 0.2s ease;
    font-weight: 500;
    font-size: 0.875rem;
    color: rgba(255, 255, 255, 0.72) !important;
    position: relative;
}
/* ── Nav: hide radio dots, icons replace them ──────────────────── */
[data-testid="stSidebar"] .stRadio > div > label > div[data-testid="stMarkdownContainer"] {
    padding-left: 4px;
}
[data-testid="stSidebar"] .stRadio > div > label > div:first-child {
    display: none !important;
}
[data-testid="stSidebar"] .stRadio > div > label::before {
    content: '';
    position: absolute;
    left: 14px;
    top: 50%;
    transform: translateY(-50%);
    width: 18px;
    height: 18px;
    background-size: 18px 18px;
    background-repeat: no-repeat;
    background-position: center;
    opacity: 0.55;
    transition: opacity 0.2s ease;
}
[data-testid="stSidebar"] .stRadio > div > label:hover::before,
[data-testid="stSidebar"] .stRadio > div [data-checked="true"]::before {
    opacity: 0.95;
}
/* Prediction — pulse */
[data-testid="stSidebar"] .stRadio > div > label:nth-of-type(1)::before {
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%236bd8cb' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M22 12h-4l-3 9L9 3l-3 9H2'/%3E%3C/svg%3E");
}
/* Dashboard — grid */
[data-testid="stSidebar"] .stRadio > div > label:nth-of-type(2)::before {
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%236bd8cb' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='3' width='7' height='7' rx='1'/%3E%3Crect x='14' y='3' width='7' height='7' rx='1'/%3E%3Crect x='3' y='14' width='7' height='7' rx='1'/%3E%3Crect x='14' y='14' width='7' height='7' rx='1'/%3E%3C/svg%3E");
}
/* Summary — document */
[data-testid="stSidebar"] .stRadio > div > label:nth-of-type(3)::before {
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%236bd8cb' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z'/%3E%3Cpath d='M14 2v6h6'/%3E%3Cline x1='16' y1='13' x2='8' y2='13'/%3E%3Cline x1='16' y1='17' x2='8' y2='17'/%3E%3C/svg%3E");
}
/* Explainability — eye */
[data-testid="stSidebar"] .stRadio > div > label:nth-of-type(4)::before {
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%236bd8cb' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z'/%3E%3Ccircle cx='12' cy='12' r='3'/%3E%3C/svg%3E");
}
/* Semantic Search — search */
[data-testid="stSidebar"] .stRadio > div > label:nth-of-type(5)::before {
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%236bd8cb' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='11' cy='11' r='8'/%3E%3Cline x1='21' y1='21' x2='16.65' y2='16.65'/%3E%3C/svg%3E");
}
/* RAG — message */
[data-testid="stSidebar"] .stRadio > div > label:nth-of-type(6)::before {
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%236bd8cb' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z'/%3E%3C/svg%3E");
}
/* QA — database */
[data-testid="stSidebar"] .stRadio > div > label:nth-of-type(7)::before {
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%236bd8cb' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cellipse cx='12' cy='5' rx='9' ry='3'/%3E%3Cpath d='M21 12c0 1.66-4 3-9 3s-9-1.34-9-3'/%3E%3Cpath d='M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] .stRadio > div > label:hover {
    background: rgba(107, 216, 203, 0.08);
    color: #fff !important;
}
[data-testid="stSidebar"] .stRadio > div > label[data-checked="true"],
[data-testid="stSidebar"] .stRadio > div [data-checked="true"] {
    background: rgba(107, 216, 203, 0.12) !important;
    color: #fff !important;
    border-left: 3px solid var(--secondary-dim);
}
[data-testid="stSidebar"] hr {
    border-color: rgba(255, 255, 255, 0.06) !important;
}
[data-testid="stSidebar"] .stTextInput input {
    background: rgba(255, 255, 255, 0.06) !important;
    border: none !important;
    color: rgba(255, 255, 255, 0.85) !important;
}

/* ── Metric cards ──────────────────────────────────────────────── */
[data-testid="stMetric"] {
    background: var(--surface-card);
    border: none;
    border-radius: var(--radius-lg);
    padding: 24px;
    box-shadow: var(--ambient-shadow);
    transition: all 0.25s ease;
}
[data-testid="stMetric"]:hover {
    box-shadow: var(--ambient-shadow-hover);
    transform: translateY(-2px);
}
[data-testid="stMetricLabel"] {
    font-size: 0.6875rem !important;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--on-surface-variant) !important;
}
[data-testid="stMetricValue"] {
    font-size: 2rem !important;
    font-weight: 700;
    color: var(--on-surface) !important;
}

/* ── Buttons — Deep Navy Primary ───────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #131b2e 0%, #1e2a45 100%);
    color: var(--on-primary);
    border: none;
    border-radius: var(--radius-default);
    padding: 11px 28px;
    font-weight: 600;
    font-size: 0.875rem;
    font-family: 'Inter', sans-serif;
    letter-spacing: 0.01em;
    transition: all 0.2s ease;
    box-shadow: 0 4px 14px -2px rgba(19, 27, 46, 0.25);
}
.stButton > button:hover {
    background: linear-gradient(135deg, #1e2a45 0%, #2a3a5c 100%);
    box-shadow: 0 6px 20px -2px rgba(19, 27, 46, 0.35);
    transform: translateY(-1px);
}
.stButton > button:active {
    transform: translateY(0);
}

/* ── Inputs — Architectural, no heavy borders ──────────────────── */
.stTextInput input, .stTextArea textarea {
    border: none;
    border-radius: var(--radius-default);
    padding: 13px 16px;
    font-family: 'Inter', sans-serif;
    font-size: 0.875rem;
    background: var(--surface-container-high);
    color: var(--on-surface);
    transition: all 0.2s ease;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    background: var(--surface-card);
    box-shadow: 0 0 0 2px rgba(118, 119, 125, 0.40);
    outline: none;
}

/* ── Select, Expander, Tabs ────────────────────────────────────── */
.stSelectbox > div > div {
    border-radius: var(--radius-default);
    border: none;
    background: var(--surface-container-high);
}
.stSelectbox > div > div:hover {
    background: var(--surface-container);
}
.streamlit-expanderHeader {
    font-weight: 600;
    font-size: 0.875rem;
    border-radius: var(--radius-default);
    color: var(--on-surface);
}
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: var(--surface-container-low);
    border-radius: 12px;
    padding: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: var(--radius-default);
    padding: 9px 22px;
    font-weight: 500;
    font-size: 0.875rem;
    color: var(--on-surface-variant);
}
.stTabs [aria-selected="true"] {
    background: var(--surface-card);
    box-shadow: var(--ambient-shadow);
    color: var(--on-surface);
}

/* ── KPI Grid — Tonal Layering, No Borders ─────────────────────── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
    gap: 16px;
    margin: 20px 0;
}
.kpi-card {
    background: var(--surface-card);
    border: none;
    border-radius: var(--radius-lg);
    padding: 24px;
    text-align: center;
    transition: all 0.25s ease;
    box-shadow: var(--ambient-shadow);
}
.kpi-card:hover {
    box-shadow: var(--ambient-shadow-hover);
    transform: translateY(-2px);
}
.kpi-card .kpi-value {
    font-size: 2rem;
    font-weight: 700;
    color: var(--on-surface);
    line-height: 1.2;
}
.kpi-card .kpi-label {
    font-size: 0.6875rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--on-surface-variant);
    margin-top: 6px;
}

/* ── Review Cards — Tonal Lift, Accent Border ──────────────────── */
.review-card {
    background: var(--surface-card);
    border: none;
    border-radius: var(--radius-lg);
    padding: 20px 24px;
    margin: 12px 0;
    border-left: 4px solid var(--surface-container);
    transition: all 0.2s ease;
    box-shadow: var(--ambient-shadow);
}
.review-card:hover {
    box-shadow: var(--ambient-shadow-hover);
}
.review-card.positive { border-left-color: var(--secondary); }
.review-card.negative { border-left-color: var(--error); }
.review-card.neutral  { border-left-color: var(--tertiary); }
.review-card .review-meta {
    font-size: 0.8125rem;
    color: var(--on-surface-variant);
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 12px;
}
.review-card .review-text {
    font-size: 0.875rem;
    line-height: 1.65;
    color: var(--on-surface);
}

/* ── Badges — Pill Shape, Sophisticated Tones ──────────────────── */
.badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: var(--radius-full);
    font-size: 0.6875rem;
    font-weight: 600;
    margin: 2px 4px 2px 0;
    letter-spacing: 0.02em;
}
.badge-indigo  { background: #e8eaf6; color: #283593; }
.badge-emerald { background: #e0f2f1; color: var(--secondary); }
.badge-amber   { background: #fff8e1; color: #e65100; }
.badge-rose    { background: var(--error-container); color: var(--error); }
.badge-sky     { background: #e1f5fe; color: #01579b; }
.badge-slate   { background: var(--surface-container-low); color: var(--on-surface-variant); }

/* ── Confidence Bars ───────────────────────────────────────────── */
.conf-row {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 5px 0;
}
.conf-label {
    min-width: 55px;
    font-size: 0.8125rem;
    font-weight: 600;
    color: var(--on-surface-variant);
    text-align: right;
}
.conf-track {
    flex: 1;
    height: 20px;
    background: var(--surface-container-low);
    border-radius: 10px;
    overflow: hidden;
}
.conf-fill {
    height: 100%;
    border-radius: 10px;
    transition: width 0.5s ease;
}
.conf-pct {
    min-width: 48px;
    text-align: right;
    font-size: 0.8125rem;
    font-weight: 500;
    color: var(--on-surface-variant);
    font-family: 'JetBrains Mono', monospace;
}

/* ── LIME Explainability Bars ──────────────────────────────────── */
.lime-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 4px 0;
}
.lime-word {
    min-width: 120px;
    text-align: right;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8125rem;
    color: var(--on-surface);
}
.lime-bar {
    height: 14px;
    border-radius: 7px;
    transition: width 0.3s ease;
}
.lime-bar.pos { background: linear-gradient(90deg, var(--secondary-dim), var(--secondary)); }
.lime-bar.neg { background: linear-gradient(90deg, #f8a89a, var(--error)); }
.lime-score {
    min-width: 72px;
    font-size: 0.75rem;
    font-family: 'JetBrains Mono', monospace;
}
.lime-score.pos { color: var(--secondary); }
.lime-score.neg { color: var(--error); }

/* ── NLP Highlights ────────────────────────────────────────────── */
.hl-pos {
    background: rgba(0, 106, 97, 0.10);
    padding: 2px 6px;
    border-radius: 4px;
    font-weight: 600;
    border-bottom: 2px solid var(--secondary);
}
.hl-neg {
    background: rgba(186, 26, 26, 0.08);
    padding: 2px 6px;
    border-radius: 4px;
    font-weight: 600;
    border-bottom: 2px solid var(--error);
}

/* ── Section Title — Editorial Spacing ─────────────────────────── */
.section-title {
    font-size: 0.6875rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: var(--outline);
    margin: 40px 0 14px 0;
    padding-bottom: 0;
    border-bottom: none;
}

/* ── Source & Summary Cards — Tonal Layering ───────────────────── */
.source-card {
    background: var(--surface-container-low);
    border: none;
    border-radius: 12px;
    padding: 14px 18px;
    margin: 8px 0;
    font-size: 0.875rem;
    line-height: 1.55;
    color: var(--on-surface);
}
.summary-block {
    background: var(--surface-card);
    border: none;
    border-radius: var(--radius-lg);
    padding: 28px;
    margin: 20px 0;
    line-height: 1.7;
    font-size: 0.9375rem;
    color: var(--on-surface);
    box-shadow: var(--ambient-shadow);
}
.summary-block h4 {
    color: var(--on-surface);
    margin: 0 0 14px 0;
    font-size: 1.125rem;
    font-weight: 700;
}

/* ── QA Context — Accent Left Border ───────────────────────────── */
.qa-context {
    background: var(--surface-container-low);
    border: none;
    border-left: 3px solid var(--secondary);
    border-radius: 12px;
    padding: 14px 18px;
    margin: 8px 0;
    font-size: 0.875rem;
    line-height: 1.55;
    color: var(--on-surface-variant);
}
.qa-context .qa-highlight {
    background: var(--tertiary-fixed);
    padding: 2px 6px;
    border-radius: 4px;
    font-weight: 600;
    color: var(--on-surface);
}

/* ── RAG Source Indicators ─────────────────────────────────────── */
.rag-source-used {
    border-left: 3px solid var(--secondary);
    background: rgba(0, 106, 97, 0.04);
}
.rag-source-unused {
    border-left: 3px solid var(--surface-container);
    opacity: 0.65;
}

/* ── Streamlit overrides for tonal consistency ─────────────────── */
.stMarkdown, .stCaption { color: var(--on-surface); }
[data-testid="stCaptionContainer"] { color: var(--on-surface-variant) !important; }
.stDataFrame { border-radius: var(--radius-lg); overflow: hidden; }
</style>
"""