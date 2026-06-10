
import base64
import io
from pathlib import Path
from datetime import date, datetime

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

APP_DIR = Path(__file__).parent
ASSETS_DIR = APP_DIR / "assets"
LOGO_PATH = ASSETS_DIR / "trustive-long.png"
SAMPLE_PATH = APP_DIR / "sample_tasks.csv"

st.set_page_config(
    page_title="Trustive Pilot Simulator",
    page_icon="✅",
    layout="wide",
    initial_sidebar_state="expanded",
)

def image_to_base64(path: Path) -> str:
    if path.exists():
        return base64.b64encode(path.read_bytes()).decode("utf-8")
    return ""

logo_b64 = image_to_base64(LOGO_PATH)

st.markdown(
    f"""
<style>
:root {{
    --trustive-bg: #080d19;
    --trustive-panel: #101827;
    --trustive-panel-2: #141f33;
    --trustive-card: #111b2d;
    --trustive-card-soft: #17243a;
    --trustive-blue: #001060;
    --trustive-blue-light: #2f5cff;
    --trustive-green: #16a34a;
    --trustive-green-2: #22c55e;
    --trustive-gold: #d6a84f;
    --trustive-text: #ffffff;
    --trustive-muted: #cbd5e1;
    --trustive-border: rgba(255,255,255,0.12);
}}

html, body, [class*="css"] {{
    color: var(--trustive-text) !important;
}}

.stApp {{
    background:
        radial-gradient(circle at top left, rgba(47,92,255,0.20), transparent 35%),
        radial-gradient(circle at top right, rgba(22,163,74,0.10), transparent 28%),
        linear-gradient(180deg, #080d19 0%, #0c1322 48%, #080d19 100%) !important;
    color: var(--trustive-text) !important;
}}

[data-testid="stHeader"] {{
    background: rgba(8,13,25,0.94) !important;
    border-bottom: 1px solid var(--trustive-border);
}}

[data-testid="stSidebar"] {{
    background: #0b1220 !important;
    border-right: 1px solid var(--trustive-border);
}}

[data-testid="stSidebar"] * {{
    color: var(--trustive-text) !important;
}}

.block-container {{
    padding-top: 2rem !important;
    max-width: 1500px !important;
}}

h1, h2, h3, h4, h5, h6, p, span, label, div {{
    color: var(--trustive-text) !important;
}}

small, .muted, [data-testid="stCaptionContainer"] {{
    color: var(--trustive-muted) !important;
}}

.trustive-hero {{
    position: relative;
    overflow: hidden;
    min-height: 260px;
    border-radius: 30px;
    padding: 44px 56px;
    margin-bottom: 32px;
    background:
        linear-gradient(112deg, rgba(0,16,96,0.98) 0%, rgba(0,16,96,0.94) 49%, rgba(16,24,39,0.98) 49.2%, rgba(17,27,45,0.96) 100%);
    border: 1px solid rgba(255,255,255,0.16);
    box-shadow: 0 28px 80px rgba(0,0,0,0.35);
}}

.trustive-hero::before {{
    content: "";
    position: absolute;
    inset: 0;
    background:
        radial-gradient(circle at 18% 15%, rgba(255,255,255,0.18), transparent 16%),
        radial-gradient(circle at 85% 85%, rgba(47,92,255,0.18), transparent 20%);
    pointer-events: none;
}}

.trustive-logo-box {{
    position: absolute;
    top: 32px;
    right: 42px;
    width: 300px;
    min-height: 92px;
    border-radius: 22px;
    background: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 18px 24px;
    box-shadow: 0 18px 45px rgba(0,0,0,0.28);
    border: 1px solid rgba(255,255,255,0.30);
}}

.trustive-logo-box img {{
    width: 100%;
    height: auto;
    display: block;
}}

.trustive-hero-content {{
    position: relative;
    z-index: 2;
    max-width: 920px;
    padding-right: 360px;
}}

.trustive-hero h1 {{
    font-size: 56px;
    line-height: 1.05;
    margin: 0 0 22px 0;
    color: #ffffff !important;
    letter-spacing: -1.8px;
    font-weight: 850;
}}

.trustive-hero p {{
    font-size: 22px;
    line-height: 1.55;
    max-width: 840px;
    color: #eaf0ff !important;
    margin: 0;
}}

.trustive-pill-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 24px;
}}

.trustive-pill {{
    display: inline-flex;
    align-items: center;
    border: 1px solid rgba(255,255,255,0.18);
    background: rgba(255,255,255,0.10);
    padding: 8px 13px;
    border-radius: 999px;
    color: #ffffff !important;
    font-size: 14px;
}}

.metric-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(180px, 1fr));
    gap: 18px;
    margin: 18px 0 24px 0;
}}

.metric-card {{
    background: linear-gradient(180deg, var(--trustive-card) 0%, #0e1728 100%);
    border: 1px solid var(--trustive-border);
    border-radius: 22px;
    padding: 22px 24px;
    min-height: 128px;
    box-shadow: 0 18px 44px rgba(0,0,0,0.26);
}}

.metric-label {{
    color: var(--trustive-muted) !important;
    font-size: 15px;
    margin-bottom: 12px;
    font-weight: 650;
}}

.metric-value {{
    color: #ffffff !important;
    font-size: 38px;
    line-height: 1.05;
    font-weight: 850;
    letter-spacing: -0.8px;
}}

.animation-card {{
    background: linear-gradient(135deg, rgba(47,92,255,0.18), rgba(22,163,74,0.13));
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 24px;
    padding: 22px 24px;
    margin: 18px 0 28px 0;
}}

.cert-ready-card {{
    background: linear-gradient(135deg, rgba(22,163,74,0.30), rgba(15,118,110,0.18), rgba(0,16,96,0.20));
    border: 1px solid rgba(34,197,94,0.65);
    border-radius: 28px;
    padding: 28px 32px;
    margin: 18px 0 28px 0;
    box-shadow: 0 22px 70px rgba(22,163,74,0.12);
}}

.cert-notready-card {{
    background: linear-gradient(135deg, rgba(245,158,11,0.22), rgba(0,16,96,0.14));
    border: 1px solid rgba(245,158,11,0.52);
    border-radius: 28px;
    padding: 28px 32px;
    margin: 18px 0 28px 0;
}}

.cert-badge {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(34,197,94,0.18);
    color: #d1fae5 !important;
    border: 1px solid rgba(34,197,94,0.70);
    border-radius: 999px;
    padding: 8px 14px;
    font-weight: 850;
    letter-spacing: 0.6px;
    margin-bottom: 16px;
}}

.cert-title {{
    color: #ffffff !important;
    font-size: 34px;
    font-weight: 900;
    letter-spacing: -0.7px;
    margin-bottom: 8px;
}}

.cert-body {{
    color: #dbeafe !important;
    font-size: 17px;
    line-height: 1.55;
}}

.status-card {{
    background: linear-gradient(90deg, rgba(22,163,74,0.18), rgba(47,92,255,0.08));
    border: 1px solid rgba(22,163,74,0.46);
    border-radius: 24px;
    padding: 24px 28px;
    margin: 14px 0 28px 0;
}}

.status-card.not-ready {{
    background: linear-gradient(90deg, rgba(245,158,11,0.16), rgba(47,92,255,0.08));
    border-color: rgba(245,158,11,0.46);
}}

.status-title {{
    color: #ffffff !important;
    font-size: 22px;
    font-weight: 850;
    margin-bottom: 8px;
}}

.status-body {{
    color: var(--trustive-muted) !important;
    font-size: 16px;
}}

.section-note {{
    color: var(--trustive-muted) !important;
    font-size: 17px;
    margin-bottom: 16px;
}}

div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {{
    border-radius: 18px !important;
    overflow: hidden !important;
    border: 1px solid var(--trustive-border) !important;
}}

[data-testid="stMetric"] {{
    background: var(--trustive-card) !important;
    border: 1px solid var(--trustive-border);
    border-radius: 18px;
    padding: 16px;
}}

.stButton > button, .stDownloadButton > button {{
    background: linear-gradient(90deg, #001060, #244cff) !important;
    color: white !important;
    border: 1px solid rgba(255,255,255,0.14) !important;
    border-radius: 12px !important;
    font-weight: 800 !important;
    padding: 0.65rem 1rem !important;
}}

.stDownloadButton > button {{
    background: linear-gradient(90deg, #15803d, #22c55e) !important;
    color: #ffffff !important;
}}

.stButton > button:hover, .stDownloadButton > button:hover {{
    filter: brightness(1.12);
    border-color: rgba(255,255,255,0.35) !important;
}}

.stTabs [data-baseweb="tab-list"] {{
    gap: 8px;
}}

.stTabs [data-baseweb="tab"] {{
    background: var(--trustive-panel) !important;
    border-radius: 12px 12px 0 0 !important;
    color: var(--trustive-muted) !important;
    border: 1px solid var(--trustive-border) !important;
}}

.stTabs [aria-selected="true"] {{
    color: #ffffff !important;
    background: #001060 !important;
}}

input, textarea, select {{
    color: #ffffff !important;
    background-color: #111827 !important;
}}

div[data-baseweb="select"] * {{
    color: #ffffff !important;
}}

[data-testid="stExpander"] {{
    background: var(--trustive-panel) !important;
    border: 1px solid var(--trustive-border) !important;
    border-radius: 16px !important;
}}

.plot-container, .js-plotly-plot {{
    border-radius: 18px;
}}

hr {{
    border-color: var(--trustive-border) !important;
}}

@media (max-width: 1100px) {{
    .trustive-hero {{
        padding: 32px 28px;
    }}
    .trustive-logo-box {{
        position: relative;
        top: auto;
        right: auto;
        width: min(280px, 80%);
        margin-bottom: 24px;
    }}
    .trustive-hero-content {{
        padding-right: 0;
    }}
    .trustive-hero h1 {{
        font-size: 40px;
    }}
    .trustive-hero p {{
        font-size: 18px;
    }}
    .metric-grid {{
        grid-template-columns: repeat(2, minmax(180px, 1fr));
    }}
}}

@media (max-width: 700px) {{
    .metric-grid {{
        grid-template-columns: 1fr;
    }}
}}
</style>
""",
    unsafe_allow_html=True,
)

def money(x):
    return f"${x:,.0f}"

def hours(x):
    return f"{x:,.1f} h"

def load_default_data():
    if SAMPLE_PATH.exists():
        return pd.read_csv(SAMPLE_PATH)
    return pd.DataFrame({
        "Task ID": ["T001", "T002", "T003", "T004"],
        "Department": ["HR", "Finance", "Legal", "Customer Support"],
        "Task Type": ["CV screening", "Invoice checking", "Contract review", "Email response"],
        "Employees": [5, 8, 4, 20],
        "Tasks per Month": [400, 600, 120, 3000],
        "Avg Time Before AI": [0.50, 0.30, 2.00, 0.12],
        "Avg Time After AI": [0.30, 0.20, 1.40, 0.08],
        "Quality Score": [0.90, 0.88, 0.82, 0.91],
        "Adoption Rate": [0.80, 0.70, 0.60, 0.75],
        "Verifier Adjustment": [0.95, 0.90, 0.70, 0.92],
        "Evidence Complete": ["Yes", "Yes", "Yes", "Yes"],
    })

def normalize_evidence(v):
    return str(v).strip().lower() in ["yes", "y", "true", "1", "complete", "completed"]

def calculate(df, assumptions):
    out = df.copy()
    numeric_cols = [
        "Employees", "Tasks per Month", "Avg Time Before AI", "Avg Time After AI",
        "Quality Score", "Adoption Rate", "Verifier Adjustment"
    ]
    for c in numeric_cols:
        out[c] = pd.to_numeric(out[c], errors="coerce").fillna(0)

    out["Evidence OK"] = out.get("Evidence Complete", "Yes").apply(normalize_evidence)
    out["Baseline Hours"] = out["Tasks per Month"] * out["Avg Time Before AI"]
    out["AI Assisted Hours"] = out["Tasks per Month"] * out["Adoption Rate"] * out["Avg Time After AI"]
    out["Raw Saved Hours"] = out["Tasks per Month"] * out["Adoption Rate"] * (out["Avg Time Before AI"] - out["Avg Time After AI"])
    out["Raw Saved Hours"] = out["Raw Saved Hours"].clip(lower=0)
    out["Quality Eligible"] = out["Quality Score"] >= assumptions["quality_threshold"]
    out["Quality Adjusted Hours"] = np.where(
        out["Quality Eligible"] & out["Evidence OK"],
        out["Raw Saved Hours"] * out["Quality Score"],
        0,
    )
    out["Verified Saved Hours"] = out["Quality Adjusted Hours"] * out["Verifier Adjustment"]
    out["Verified Value"] = out["Verified Saved Hours"] * assumptions["hourly_cost"]
    out["Enterprise Retained Value"] = out["Verified Value"] * assumptions["enterprise_share"]
    out["Worker Benefit Pool"] = out["Verified Value"] * assumptions["worker_share"]
    out["Trustive Assurance Fee"] = out["Verified Value"] * assumptions["trustive_share"]
    out["Verification Status"] = np.where(
        (out["Quality Eligible"]) & (out["Evidence OK"]) & (out["Verifier Adjustment"] >= assumptions["verification_threshold"]),
        "Pass",
        np.where(out["Evidence OK"], "Conditional", "Evidence Missing"),
    )
    return out

def scenario_apply(df, scenario):
    settings = {
        "Conservative": {"adoption": 0.40, "time_reduction": 0.10, "quality": 0.85, "verifier": 0.75},
        "Realistic": {"adoption": 0.65, "time_reduction": 0.25, "quality": 0.90, "verifier": 0.85},
        "Optimistic": {"adoption": 0.85, "time_reduction": 0.40, "quality": 0.92, "verifier": 0.90},
    }[scenario]
    out = df.copy()
    out["Adoption Rate"] = settings["adoption"]
    out["Avg Time After AI"] = pd.to_numeric(out["Avg Time Before AI"], errors="coerce").fillna(0) * (1 - settings["time_reduction"])
    out["Quality Score"] = settings["quality"]
    out["Verifier Adjustment"] = settings["verifier"]
    return out

def fig_dark(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#ffffff"),
        title_font=dict(color="#ffffff"),
        legend=dict(font=dict(color="#ffffff")),
        margin=dict(l=20, r=20, t=55, b=20),
    )
    fig.update_xaxes(color="#cbd5e1", gridcolor="rgba(255,255,255,0.10)")
    fig.update_yaxes(color="#cbd5e1", gridcolor="rgba(255,255,255,0.10)")
    return fig

def create_certificate_pdf(
    company_name,
    pilot_days,
    employees_in_pilot,
    scenario,
    total_verified_hours,
    total_verified_value,
    worker_pool,
    verification_pass_rate,
    t_cert_ready,
    certificate_id,
):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=landscape(A4))
    width, height = landscape(A4)

    # Colors
    navy = colors.HexColor("#001060")
    dark = colors.HexColor("#071126")
    panel = colors.HexColor("#0f1b31")
    green = colors.HexColor("#16a34a")
    gold = colors.HexColor("#d6a84f")
    white = colors.white
    muted = colors.HexColor("#cbd5e1")

    # Background
    c.setFillColor(dark)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # Decorative panels
    c.setFillColor(navy)
    c.roundRect(18*mm, 18*mm, width - 36*mm, height - 36*mm, 16*mm, fill=1, stroke=0)

    c.setFillColor(panel)
    c.roundRect(26*mm, 26*mm, width - 52*mm, height - 52*mm, 12*mm, fill=1, stroke=0)

    # Border
    c.setStrokeColor(gold)
    c.setLineWidth(2.0)
    c.roundRect(31*mm, 31*mm, width - 62*mm, height - 62*mm, 10*mm, fill=0, stroke=1)
    c.setStrokeColor(colors.Color(1,1,1,0.25))
    c.setLineWidth(0.75)
    c.roundRect(36*mm, 36*mm, width - 72*mm, height - 72*mm, 8*mm, fill=0, stroke=1)

    # Logo white box
    if LOGO_PATH.exists():
        try:
            logo = ImageReader(str(LOGO_PATH))
            c.setFillColor(white)
            c.roundRect(width - 93*mm, height - 58*mm, 58*mm, 24*mm, 5*mm, fill=1, stroke=0)
            c.drawImage(logo, width - 88*mm, height - 53*mm, 48*mm, 14*mm, preserveAspectRatio=True, mask="auto")
        except Exception:
            pass

    # Certificate badge
    c.setFillColor(green if t_cert_ready else colors.HexColor("#d97706"))
    c.roundRect(40*mm, height - 56*mm, 68*mm, 11*mm, 5*mm, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(74*mm, height - 52.5*mm, "T-CERT PILOT CERTIFICATE")

    # Title
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 33)
    c.drawCentredString(width/2, height - 78*mm, "Certificate of Verified AI Productivity")

    c.setFillColor(gold)
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width/2, height - 88*mm, "Trustive Pilot Simulation - T-Cert Readiness")

    # Main text
    c.setFillColor(muted)
    c.setFont("Helvetica", 12)
    c.drawCentredString(width/2, height - 104*mm, "This certificate confirms that the simulated pilot has been assessed using Trustive's")
    c.drawCentredString(width/2, height - 111*mm, "quality threshold, evidence completeness, verifier adjustment, and benefit-allocation logic.")

    # Company
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(width/2, height - 132*mm, company_name[:60])

    # Status seal
    seal_x = width - 68*mm
    seal_y = 70*mm
    c.setFillColor(green if t_cert_ready else colors.HexColor("#d97706"))
    c.circle(seal_x, seal_y, 24*mm, fill=1, stroke=0)
    c.setStrokeColor(white)
    c.setLineWidth(1.2)
    c.circle(seal_x, seal_y, 20*mm, fill=0, stroke=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 15)
    c.drawCentredString(seal_x, seal_y + 4*mm, "T-CERT")
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(seal_x, seal_y - 5*mm, "READY" if t_cert_ready else "PENDING")

    # Metrics boxes
    metric_y = 82*mm
    metric_w = 45*mm
    metric_h = 25*mm
    start_x = 42*mm
    gap = 7*mm

    metrics = [
        ("Verified Saved Hours", f"{total_verified_hours:,.1f} h"),
        ("Verified Value", f"${total_verified_value:,.0f}"),
        ("Worker Benefit Pool", f"${worker_pool:,.0f}"),
        ("Verification Pass Rate", f"{verification_pass_rate:.1%}"),
    ]

    for i, (label, value) in enumerate(metrics):
        x = start_x + i * (metric_w + gap)
        c.setFillColor(colors.HexColor("#111b2d"))
        c.roundRect(x, metric_y, metric_w, metric_h, 4*mm, fill=1, stroke=0)
        c.setStrokeColor(colors.Color(1,1,1,0.16))
        c.roundRect(x, metric_y, metric_w, metric_h, 4*mm, fill=0, stroke=1)
        c.setFillColor(muted)
        c.setFont("Helvetica-Bold", 7.5)
        c.drawCentredString(x + metric_w/2, metric_y + 16*mm, label)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 13)
        c.drawCentredString(x + metric_w/2, metric_y + 7*mm, value)

    # Certification statement
    c.setFillColor(green if t_cert_ready else colors.HexColor("#d97706"))
    c.roundRect(42*mm, 55*mm, 150*mm, 13*mm, 4*mm, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 11)
    status_text = "CERTIFICATION STATUS: READY FOR T-CERT PILOT REVIEW" if t_cert_ready else "CERTIFICATION STATUS: NOT READY - FURTHER VERIFICATION REQUIRED"
    c.drawCentredString(117*mm, 59.2*mm, status_text)

    # Footer fields
    c.setFillColor(muted)
    c.setFont("Helvetica", 8.5)
    c.drawString(42*mm, 43*mm, f"Certificate ID: {certificate_id}")
    c.drawString(42*mm, 38*mm, f"Issue date: {date.today().isoformat()}")
    c.drawString(42*mm, 33*mm, f"Pilot duration: {pilot_days} working days | Employees in pilot: {employees_in_pilot} | Scenario: {scenario}")

    c.setFillColor(colors.Color(1,1,1,0.70))
    c.setFont("Helvetica-Oblique", 7.5)
    c.drawString(42*mm, 25*mm, "Simulation certificate for demonstration and pilot-planning purposes. Final certification requires independent verifier review and approved evidence handling.")

    # Signature lines
    c.setStrokeColor(colors.Color(1,1,1,0.30))
    c.line(width - 105*mm, 42*mm, width - 55*mm, 42*mm)
    c.setFillColor(muted)
    c.setFont("Helvetica", 8)
    c.drawCentredString(width - 80*mm, 37*mm, "Trustive Assurance Review")

    c.save()
    buffer.seek(0)
    return buffer.getvalue()

# Sidebar controls
st.sidebar.title("Simulation Controls")
company_name = st.sidebar.text_input("Company / Pilot Name", "Trustive Demo Enterprise Pilot")
pilot_days = st.sidebar.number_input("Pilot Working Days", min_value=1, max_value=365, value=60, step=1)
employees_in_pilot = st.sidebar.number_input("Number of Employees in Pilot", min_value=1, max_value=100000, value=100, step=1)
hourly_cost = st.sidebar.number_input("Average Hourly Cost - USD / hour", min_value=1.0, max_value=1000.0, value=35.0, step=1.0)
ai_cost_per_employee = st.sidebar.number_input("AI Tool Monthly Cost / Employee", min_value=0.0, max_value=1000.0, value=25.0, step=1.0)
pilot_cost = st.sidebar.number_input("Pilot / Assurance Fixed Cost", min_value=0.0, max_value=1000000.0, value=5000.0, step=500.0)

quality_threshold = st.sidebar.slider("Minimum Quality Threshold", 0.50, 1.00, 0.85, 0.01)
verification_threshold = st.sidebar.slider("Verification Pass Threshold", 0.50, 1.00, 0.80, 0.01)

st.sidebar.subheader("Value Allocation")
enterprise_share = st.sidebar.slider("Enterprise Retained Value Share", 0.0, 1.0, 0.60, 0.01)
worker_share = st.sidebar.slider("Worker / T-Time / T-Social Share", 0.0, 1.0, 0.30, 0.01)
trustive_share = max(0.0, 1.0 - enterprise_share - worker_share)
st.sidebar.caption(f"Trustive Assurance / Platform Fee auto-balances to {trustive_share:.0%}")

scenario = st.sidebar.selectbox("Scenario Preset", ["Realistic", "Conservative", "Optimistic", "Custom"], index=0)

assumptions = {
    "quality_threshold": quality_threshold,
    "verification_threshold": verification_threshold,
    "hourly_cost": hourly_cost,
    "enterprise_share": enterprise_share,
    "worker_share": worker_share,
    "trustive_share": trustive_share,
}

# Hero
logo_html = f'<img src="data:image/png;base64,{logo_b64}" alt="Trustive logo">' if logo_b64 else '<strong style="color:#001060;font-size:28px;">trustive</strong>'
st.markdown(
    f"""
<div class="trustive-hero">
    <div class="trustive-logo-box">{logo_html}</div>
    <div class="trustive-hero-content">
        <h1>Trustive Pilot Simulator</h1>
        <p>Interactive dark-mode dashboard for modeling AI productivity savings, independent verification, human-centered benefit allocation, and T-Cert readiness.</p>
        <div class="trustive-pill-row">
            <span class="trustive-pill">Verified saved hours</span>
            <span class="trustive-pill">Enterprise ROI</span>
            <span class="trustive-pill">T-Time / T-Social</span>
            <span class="trustive-pill">T-Cert readiness</span>
        </div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown("## 1. Editable Pilot Task Data")
st.markdown('<div class="section-note">Edit the table directly. Use decimal percentages: 0.85 = 85%. Evidence Complete should be Yes, Complete, True, or 1 to qualify.</div>', unsafe_allow_html=True)

default_df = load_default_data()
if scenario != "Custom":
    default_df = scenario_apply(default_df, scenario)

edited_df = st.data_editor(
    default_df,
    use_container_width=True,
    num_rows="dynamic",
    hide_index=True,
    column_config={
        "Quality Score": st.column_config.NumberColumn(format="%.2f", min_value=0.0, max_value=1.0),
        "Adoption Rate": st.column_config.NumberColumn(format="%.2f", min_value=0.0, max_value=1.0),
        "Verifier Adjustment": st.column_config.NumberColumn(format="%.2f", min_value=0.0, max_value=1.0),
    },
)

calc = calculate(edited_df, assumptions)

total_baseline = calc["Baseline Hours"].sum()
total_raw_saved = calc["Raw Saved Hours"].sum()
total_verified_hours = calc["Verified Saved Hours"].sum()
total_verified_value = calc["Verified Value"].sum()
enterprise_value = calc["Enterprise Retained Value"].sum()
worker_pool = calc["Worker Benefit Pool"].sum()
trustive_fee = calc["Trustive Assurance Fee"].sum()
pilot_months = pilot_days / 30
ai_cost_total = employees_in_pilot * ai_cost_per_employee * pilot_months
total_cost = ai_cost_total + pilot_cost
roi = ((enterprise_value - total_cost) / total_cost) if total_cost > 0 else 0
verification_pass_rate = (calc["Verification Status"].eq("Pass").mean()) if len(calc) else 0
t_cert_ready = (total_verified_hours > 0) and (verification_pass_rate >= verification_threshold)

st.markdown("## 2. Run Pilot Simulation Animation")
st.markdown(
    """
<div class="animation-card">
    <div class="status-title">Animated pilot run</div>
    <div class="status-body">Click the button below to animate adoption from 0% to the selected scenario. The KPIs will build up step-by-step so you can present the simulation live.</div>
</div>
""",
    unsafe_allow_html=True,
)

run_animation = st.button("▶ Run Simulation Animation", use_container_width=True)

if run_animation:
    progress = st.progress(0)
    placeholder = st.empty()
    frames = np.linspace(0.05, 1.0, 24)
    final_adoption = edited_df["Adoption Rate"].copy()
    for i, factor in enumerate(frames):
        temp = edited_df.copy()
        temp["Adoption Rate"] = final_adoption * factor
        calc_temp = calculate(temp, assumptions)
        temp_verified_hours = calc_temp["Verified Saved Hours"].sum()
        temp_verified_value = calc_temp["Verified Value"].sum()
        temp_worker_pool = calc_temp["Worker Benefit Pool"].sum()
        temp_enterprise_value = calc_temp["Enterprise Retained Value"].sum()
        temp_pass_rate = calc_temp["Verification Status"].eq("Pass").mean() if len(calc_temp) else 0

        placeholder.markdown(
            f"""
<div class="metric-grid">
    <div class="metric-card"><div class="metric-label">Simulation Progress</div><div class="metric-value">{int(factor*100)}%</div></div>
    <div class="metric-card"><div class="metric-label">Verified Saved Hours</div><div class="metric-value">{hours(temp_verified_hours)}</div></div>
    <div class="metric-card"><div class="metric-label">Verified Value</div><div class="metric-value">{money(temp_verified_value)}</div></div>
    <div class="metric-card"><div class="metric-label">Enterprise Retained Value</div><div class="metric-value">{money(temp_enterprise_value)}</div></div>
    <div class="metric-card"><div class="metric-label">Worker Benefit Pool</div><div class="metric-value">{money(temp_worker_pool)}</div></div>
    <div class="metric-card"><div class="metric-label">Verification Pass Rate</div><div class="metric-value">{temp_pass_rate:.1%}</div></div>
    <div class="metric-card"><div class="metric-label">Current Adoption Factor</div><div class="metric-value">{factor:.0%}</div></div>
    <div class="metric-card"><div class="metric-label">T-Cert Direction</div><div class="metric-value">{"Ready" if (temp_verified_hours > 0 and temp_pass_rate >= verification_threshold) else "Building"}</div></div>
</div>
""",
            unsafe_allow_html=True,
        )
        progress.progress(int((i + 1) / len(frames) * 100))
    st.success("Pilot simulation animation completed.")

st.markdown("## 3. Executive Dashboard")
st.markdown(
    f"""
<div class="metric-grid">
    <div class="metric-card"><div class="metric-label">Verified Saved Hours</div><div class="metric-value">{hours(total_verified_hours)}</div></div>
    <div class="metric-card"><div class="metric-label">Verified Value</div><div class="metric-value">{money(total_verified_value)}</div></div>
    <div class="metric-card"><div class="metric-label">Enterprise ROI</div><div class="metric-value">{roi:.1%}</div></div>
    <div class="metric-card"><div class="metric-label">Worker Benefit Pool</div><div class="metric-value">{money(worker_pool)}</div></div>
    <div class="metric-card"><div class="metric-label">Baseline Hours</div><div class="metric-value">{hours(total_baseline)}</div></div>
    <div class="metric-card"><div class="metric-label">Raw Saved Hours</div><div class="metric-value">{hours(total_raw_saved)}</div></div>
    <div class="metric-card"><div class="metric-label">Verification Pass Rate</div><div class="metric-value">{verification_pass_rate:.1%}</div></div>
    <div class="metric-card"><div class="metric-label">T-Cert Readiness</div><div class="metric-value">{"Ready" if t_cert_ready else "Not Ready"}</div></div>
</div>
""",
    unsafe_allow_html=True,
)

certificate_id = f"TRUSTIVE-TCERT-{datetime.now().strftime('%Y%m%d')}-{abs(hash(company_name + scenario)) % 100000:05d}"
cert_pdf = create_certificate_pdf(
    company_name=company_name,
    pilot_days=pilot_days,
    employees_in_pilot=employees_in_pilot,
    scenario=scenario,
    total_verified_hours=total_verified_hours,
    total_verified_value=total_verified_value,
    worker_pool=worker_pool,
    verification_pass_rate=verification_pass_rate,
    t_cert_ready=t_cert_ready,
    certificate_id=certificate_id,
)

if t_cert_ready:
    st.markdown(
        f"""
<div class="cert-ready-card">
    <div class="cert-badge">✅ T-CERT READY</div>
    <div class="cert-title">Certification Ready</div>
    <div class="cert-body">
        The simulated pilot meets the required verification threshold and has verified saved hours.
        You can download a formal Trustive T-Cert pilot certificate PDF below.
        <br><br>
        <strong>Certificate ID:</strong> {certificate_id}
    </div>
</div>
""",
        unsafe_allow_html=True,
    )
    st.download_button(
        "⬇ Download T-Cert Certificate PDF",
        data=cert_pdf,
        file_name=f"{certificate_id}.pdf",
        mime="application/pdf",
        use_container_width=True,
    )
else:
    st.markdown(
        f"""
<div class="cert-notready-card">
    <div class="cert-title">Certification Not Ready</div>
    <div class="cert-body">
        The simulated pilot does not yet meet the T-Cert readiness rule. Improve verification pass rate,
        quality scores, evidence completeness, or verified saved hours before issuing a certificate.
    </div>
</div>
""",
        unsafe_allow_html=True,
    )
    with st.expander("Preview certificate anyway"):
        st.download_button(
            "⬇ Download Pending Review Certificate PDF",
            data=cert_pdf,
            file_name=f"{certificate_id}_PENDING.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

tab1, tab2, tab3, tab4 = st.tabs(["Charts", "Calculated Data", "Scenario Comparison", "Evidence Summary"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        by_dept = calc.groupby("Department", as_index=False)[["Baseline Hours", "Raw Saved Hours", "Verified Saved Hours"]].sum()
        fig = px.bar(
            by_dept,
            x="Department",
            y=["Baseline Hours", "Raw Saved Hours", "Verified Saved Hours"],
            barmode="group",
            title="Department Hours Comparison",
        )
        st.plotly_chart(fig_dark(fig), use_container_width=True)
    with c2:
        allocation = pd.DataFrame({
            "Category": ["Enterprise Retained Value", "Worker / T-Time / T-Social", "Trustive Assurance Fee"],
            "Value": [enterprise_value, worker_pool, trustive_fee],
        })
        fig2 = px.pie(allocation, names="Category", values="Value", title="Verified Value Allocation")
        st.plotly_chart(fig_dark(fig2), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig3 = px.bar(calc, x="Task ID", y="Quality Score", color="Verification Status", title="Quality Score by Task")
        st.plotly_chart(fig_dark(fig3), use_container_width=True)
    with c4:
        fig4 = px.bar(calc, x="Task ID", y="Verified Value", color="Department", title="Verified Value by Task")
        st.plotly_chart(fig_dark(fig4), use_container_width=True)

with tab2:
    display_cols = [
        "Task ID", "Department", "Task Type", "Baseline Hours", "Raw Saved Hours",
        "Quality Adjusted Hours", "Verified Saved Hours", "Verified Value",
        "Verification Status"
    ]
    st.dataframe(calc[display_cols], use_container_width=True, hide_index=True)

with tab3:
    scenario_rows = []
    base_df = load_default_data()
    for sc in ["Conservative", "Realistic", "Optimistic"]:
        sc_df = scenario_apply(base_df, sc)
        sc_calc = calculate(sc_df, assumptions)
        sc_enterprise = sc_calc["Enterprise Retained Value"].sum()
        sc_verified_value = sc_calc["Verified Value"].sum()
        sc_worker = sc_calc["Worker Benefit Pool"].sum()
        sc_roi = ((sc_enterprise - total_cost) / total_cost) if total_cost > 0 else 0
        scenario_rows.append({
            "Scenario": sc,
            "Verified Saved Hours": sc_calc["Verified Saved Hours"].sum(),
            "Verified Value": sc_verified_value,
            "Enterprise ROI": sc_roi,
            "Worker Benefit Pool": sc_worker,
            "Verification Pass Rate": sc_calc["Verification Status"].eq("Pass").mean(),
        })
    sc_table = pd.DataFrame(scenario_rows)
    st.dataframe(sc_table, use_container_width=True, hide_index=True)
    fig5 = px.bar(sc_table, x="Scenario", y="Verified Saved Hours", title="Scenario Comparison - Verified Saved Hours")
    st.plotly_chart(fig_dark(fig5), use_container_width=True)

with tab4:
    st.markdown("### Pilot Evidence Summary")
    st.markdown(
        f"""
**Company / Pilot:** {company_name}  
**Pilot working days:** {pilot_days}  
**Employees in pilot:** {employees_in_pilot}  
**Selected scenario:** {scenario}  

**Baseline hours:** {hours(total_baseline)}  
**Raw saved hours:** {hours(total_raw_saved)}  
**Verified saved hours:** {hours(total_verified_hours)}  
**Verified economic value:** {money(total_verified_value)}  

**Enterprise retained value:** {money(enterprise_value)}  
**Worker / T-Time / T-Social benefit pool:** {money(worker_pool)}  
**Trustive assurance / platform fee:** {money(trustive_fee)}  
**AI tool cost:** {money(ai_cost_total)}  
**Pilot / assurance fixed cost:** {money(pilot_cost)}  
**Enterprise ROI:** {roi:.1%}  
**Verification pass rate:** {verification_pass_rate:.1%}  
**T-Cert readiness:** {"Ready" if t_cert_ready else "Not Ready"}  

This simulation treats AI and LLMs as controlled assurance accelerators, not autonomous judges. Verified saved hours are calculated only after quality thresholding, evidence completeness, and verifier adjustment.
"""
    )

st.markdown("## 4. Export Evidence")
export_csv = calc.to_csv(index=False).encode("utf-8")
st.download_button("Download Calculated Results CSV", export_csv, "trustive_pilot_results.csv", "text/csv", use_container_width=True)

summary = pd.DataFrame({
    "Metric": [
        "Company / Pilot", "Pilot Working Days", "Employees in Pilot", "Selected Scenario",
        "Baseline Hours", "Raw Saved Hours", "Verified Saved Hours", "Verified Value",
        "Enterprise Retained Value", "Worker Benefit Pool", "Trustive Assurance Fee",
        "AI Tool Cost", "Pilot Fixed Cost", "Enterprise ROI", "Verification Pass Rate", "T-Cert Readiness"
    ],
    "Value": [
        company_name, pilot_days, employees_in_pilot, scenario,
        total_baseline, total_raw_saved, total_verified_hours, total_verified_value,
        enterprise_value, worker_pool, trustive_fee, ai_cost_total, pilot_cost, roi,
        verification_pass_rate, "Ready" if t_cert_ready else "Not Ready"
    ]
})
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    summary.to_excel(writer, index=False, sheet_name="Executive Summary")
    calc.to_excel(writer, index=False, sheet_name="Calculated Results")
st.download_button(
    "Download Excel Evidence Pack",
    buffer.getvalue(),
    "trustive_pilot_evidence_pack.xlsx",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
)

st.caption("Trustive Pilot Simulator - dark-mode web dashboard prototype.")
