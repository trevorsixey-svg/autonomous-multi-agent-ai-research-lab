"""Streamlit interface for the Autonomous Research Lab."""

import copy
from io import BytesIO

import pandas as pd
import plotly.express as px
import plotly.io as pio
import streamlit as st
from pypdf import PdfReader

from research_lab.models import LocalDocument, ResearchReport, ResearchRequest
from research_lab.orchestrator import run_research
from research_lab.storage import RunStore

# Branded Plotly template used by all analytical charts.
_modern_template = copy.deepcopy(pio.templates["plotly_white"])
_modern_template.layout.update(
    paper_bgcolor="rgba(255,255,255,0)",
    plot_bgcolor="rgba(255,255,255,0)",
    font={"family": "DM Sans, Inter, sans-serif", "size": 12, "color": "#526176"},
    colorway=["#8B7CF6", "#1E3A5F", "#27A9C0", "#D8AC58", "#9278D6", "#5E9F84"],
    title={
        "font": {"family": "Manrope, DM Sans, sans-serif", "size": 16, "color": "#17243A"},
        "x": 0.025,
        "xanchor": "left",
    },
    xaxis={
        "showgrid": True,
        "gridcolor": "#E8EEF5",
        "zeroline": False,
        "linecolor": "#DCE5EE",
        "ticks": "outside",
        "tickfont": {"color": "#718096", "size": 11},
    },
    yaxis={
        "showgrid": True,
        "gridcolor": "#E8EEF5",
        "zeroline": False,
        "linecolor": "#DCE5EE",
        "ticks": "outside",
        "tickfont": {"color": "#718096", "size": 11},
    },
    legend={"bgcolor": "rgba(255,255,255,0)", "font": {"size": 11, "color": "#526176"}},
    hoverlabel={
        "bgcolor": "#14243A",
        "bordercolor": "#8B7CF6",
        "font": {"color": "#F8FAFC", "family": "DM Sans, sans-serif", "size": 12},
    },
    margin={"l": 48, "r": 24, "t": 62, "b": 46},
)
pio.templates["portfolio_modern"] = _modern_template
pio.templates.default = "portfolio_modern"

st.set_page_config(
    page_title="Autonomous Research Lab",
    page_icon="⌘",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
@import url("https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700&display=swap");

    :root{--ink:#17243a;--muted:#66778d;--line:#dfe7ef;--navy:#101d31;--teal:#0d9488;--cyan:#45b8c7;--canvas:#f3f6fa}
    .stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:var(--canvas);color:var(--ink)}
    .block-container{max-width:1500px;padding:1.25rem 2rem 3rem}
    [data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--line)}
    [data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] h1,[data-testid="stMarkdownContainer"] h2,[data-testid="stMarkdownContainer"] h3,label{color:var(--ink)}
    [data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{color:var(--muted)}
    .hero{padding:2.1rem 2.3rem;border-radius:23px;background:linear-gradient(118deg,#101d31 0%,#173b55 58%,#087b78 100%);color:#fff;margin-bottom:1.2rem;box-shadow:0 16px 40px rgba(16,29,49,.15)}
    .hero .eyebrow{font-size:.7rem;letter-spacing:.17em;text-transform:uppercase;font-weight:850;color:#b9e8e7}
    .hero h1{font-size:clamp(2.1rem,4vw,3.2rem);line-height:1.05;letter-spacing:-.045em;color:#fff;margin:.65rem 0}
    .hero p{color:#e0edf3;max-width:900px;line-height:1.65;margin:0}
    .hero .chips{display:flex;gap:8px;flex-wrap:wrap;margin-top:1.1rem}
    .hero .chips span{font-size:.72rem;color:#e8f7f6;border:1px solid rgba(255,255,255,.23);background:rgba(255,255,255,.08);border-radius:999px;padding:6px 10px}
    .section-kicker{font-size:.68rem;letter-spacing:.15em;text-transform:uppercase;color:var(--teal);font-weight:850;margin:.4rem 0 .2rem}
    .section-title{font-size:1.4rem;letter-spacing:-.03em;font-weight:780;color:var(--ink);margin:0}
    .section-copy{font-size:.9rem;color:var(--muted);margin:.2rem 0 1rem}
    [data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:14px;padding:13px 15px;box-shadow:0 5px 16px rgba(24,48,74,.04)}
    [data-testid="stPlotlyChart"],[data-testid="stDataFrame"]{background:#fff;border:1px solid var(--line);border-radius:14px;padding:7px}
    .notice{border:1px solid #d7e6ed;background:#eaf3f7;border-radius:12px;padding:.85rem 1rem;color:#31516a;font-size:.85rem;line-height:1.55;margin:.6rem 0 1rem}
    .footer{border-top:1px solid var(--line);margin-top:2rem;padding-top:1rem;color:#75849a;font-size:.78rem}
    .stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:700;min-height:2.5rem}
    @media(max-width:800px){.block-container{padding:1rem}.hero{padding:1.5rem}}
    
/* Premium product-shell design system */
:root{--brand-accent:#8B7CF6;--brand-accent-rgb:139,124,246;--brand-dark:#11162C;--brand-mid:#2B315B;--brand-deep:#126D78}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:radial-gradient(ellipse at 92% 0%,rgba(139,124,246,.075),transparent 31%),linear-gradient(180deg,#f8faff 0%,#f2f5fa 100%)!important}
[data-testid="stHeader"]{background:rgba(248,250,255,.78)!important;backdrop-filter:blur(14px)}
.block-container{max-width:1580px!important;padding-top:1.15rem!important;padding-bottom:3.2rem!important}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#11162C 0%,#2B315B 58%,#126D78 100%)!important;border-right:1px solid rgba(255,255,255,.08)!important}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{background:transparent!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong,[data-testid="stSidebar"] label,[data-testid="stSidebar"] [data-testid="stWidgetLabel"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#d9e4f2!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong{color:#fff!important}
[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.12)!important}
.product-brand{display:flex;align-items:center;gap:12px;padding:13px 12px;margin:0 0 15px;border:1px solid rgba(255,255,255,.13);border-radius:16px;background:linear-gradient(135deg,rgba(255,255,255,.11),rgba(255,255,255,.035));box-shadow:0 12px 28px rgba(0,0,0,.12)}
.product-mark{display:grid;place-items:center;flex:0 0 42px;height:42px;border-radius:13px;color:#fff;font-size:22px;font-weight:800;background:linear-gradient(145deg,var(--brand-accent),var(--brand-deep));box-shadow:0 7px 18px rgba(139,124,246,.25)}
.product-copy{display:flex;flex:1;min-width:0;flex-direction:column;gap:3px}.product-copy strong{font-size:.78rem;letter-spacing:.09em;line-height:1.2;color:#fff}.product-copy span{font-size:.62rem;letter-spacing:.12em;text-transform:uppercase;color:#aebed1}.product-index{font-size:.7rem;font-weight:800;color:#cbd8e8;border-left:1px solid rgba(255,255,255,.14);padding-left:10px}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]{gap:6px}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label{width:100%;padding:9px 11px;border:1px solid transparent;border-radius:11px;background:rgba(255,255,255,.035);transition:all .16s ease}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label:hover{background:rgba(255,255,255,.09);border-color:rgba(255,255,255,.1)}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label:has(input:checked){background:linear-gradient(100deg,rgba(139,124,246,.28),rgba(255,255,255,.075));border-color:rgba(139,124,246,.48);box-shadow:inset 3px 0 0 var(--brand-accent)}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{font-size:.84rem;font-weight:620;color:#dce8f5!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p{color:#fff!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div{background:rgba(255,255,255,.09)!important;border-color:rgba(255,255,255,.18)!important;color:#fff!important}
[data-testid="stSidebar"] [data-baseweb="select"] input{color:#fff!important}
[data-testid="stSidebar"] .stButton>button{border:1px solid rgba(255,255,255,.18)!important;border-radius:11px!important;background:rgba(255,255,255,.085)!important;color:#f7fbff!important;font-weight:680;transition:all .16s ease}
[data-testid="stSidebar"] .stButton>button:hover{background:rgba(139,124,246,.22)!important;border-color:rgba(139,124,246,.48)!important;transform:translateY(-1px)}
.hero{position:relative;isolation:isolate;overflow:hidden;border:1px solid rgba(255,255,255,.12)!important;border-radius:25px!important;padding:2.35rem 2.55rem!important;background:radial-gradient(circle at 83% 22%,rgba(139,124,246,.34),transparent 27%),linear-gradient(118deg,#11162C 0%,#2B315B 58%,#126D78 100%)!important;box-shadow:0 22px 55px rgba(17,31,53,.18)!important}
.hero:before{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;opacity:.18;background-image:linear-gradient(rgba(255,255,255,.22) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.22) 1px,transparent 1px);background-size:34px 34px;mask-image:linear-gradient(90deg,transparent 5%,#000 100%)}
.hero:after{content:"";position:absolute;z-index:-1;width:310px;height:310px;right:-95px;top:-180px;border:1px solid rgba(255,255,255,.23);border-radius:50%;box-shadow:0 0 0 32px rgba(255,255,255,.045),0 0 0 70px rgba(255,255,255,.025)}
.hero h1{font-size:clamp(2.25rem,4.5vw,3.55rem)!important;letter-spacing:-.055em!important;line-height:1.02!important;color:#fff!important}
.hero p{font-size:.98rem!important;max-width:900px!important;color:#e5eef8!important}
.hero .eyebrow{font-size:.68rem!important;letter-spacing:.19em!important;color:#c8dcf3!important}
.section-title{font-size:1.5rem!important;letter-spacing:-.04em!important;font-weight:790!important}
.section-copy{font-size:.92rem!important;line-height:1.55!important;color:#697b91!important}
.section-kicker{letter-spacing:.17em!important;font-size:.67rem!important;color:var(--brand-accent)!important}
[data-testid="stMetric"]{position:relative;overflow:hidden;background:linear-gradient(180deg,#fff 0%,#fbfcff 100%)!important;border:1px solid #e1e8f1!important;border-radius:17px!important;padding:17px 18px!important;box-shadow:0 8px 22px rgba(22,42,70,.055)!important;transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease}
[data-testid="stMetric"]:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:linear-gradient(180deg,var(--brand-accent),var(--brand-deep))}
[data-testid="stMetric"]:hover{transform:translateY(-2px);box-shadow:0 15px 30px rgba(22,42,70,.1)!important;border-color:#cbd8e8!important}
[data-testid="stMetricLabel"] p{font-size:.76rem!important;font-weight:680!important;color:#708096!important}
[data-testid="stMetricValue"]{font-size:1.65rem!important;font-weight:790!important;letter-spacing:-.04em;color:#15263d!important}
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"]{background:#fff!important;border:1px solid #e2e9f1!important;border-radius:17px!important;padding:9px!important;box-shadow:0 7px 20px rgba(22,42,70,.04)!important}
[data-testid="stTabs"] [data-baseweb="tab-list"]{gap:7px;border-bottom:1px solid #e3eaf2}
[data-testid="stTabs"] button[role="tab"]{border-radius:10px 10px 0 0;font-weight:680;padding:.75rem 1rem}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:var(--brand-accent)!important;border-bottom-color:var(--brand-accent)!important}
div[data-testid="stExpander"]{background:#fff;border:1px solid #e2e9f1;border-radius:13px;overflow:hidden}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea{border-radius:10px!important;border-color:#dbe4ee!important;background:#fff!important}
[data-baseweb="select"]>div{border-radius:10px!important;border-color:#dbe4ee!important}
.stButton>button,.stDownloadButton>button{min-height:2.65rem;border-radius:11px!important;font-weight:720!important;transition:transform .16s ease,box-shadow .16s ease,filter .16s ease}
.stButton>button[kind="primary"],.stButton>button[data-testid="stBaseButton-primary"]{background:linear-gradient(110deg,var(--brand-accent),var(--brand-deep))!important;color:#fff!important;border:0!important;box-shadow:0 7px 18px rgba(139,124,246,.2)!important}
.stButton>button[kind="primary"]:hover,.stButton>button[data-testid="stBaseButton-primary"]:hover{filter:brightness(1.06);transform:translateY(-1px);box-shadow:0 11px 24px rgba(139,124,246,.26)!important}
.stDownloadButton>button{background:#fff!important;border:1px solid #d9e3ee!important;color:#304761!important}
.stDownloadButton>button:hover{border-color:var(--brand-accent)!important;transform:translateY(-1px)}
[data-testid="stAlert"]{border-radius:13px!important}
[data-testid="stProgressBar"]>div>div{background:linear-gradient(90deg,var(--brand-accent),var(--brand-deep))!important}
.footer{border-top:1px solid #e0e7f0;margin-top:2.2rem;padding-top:1.15rem;color:#75849a;font-size:.78rem}
button:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid rgba(139,124,246,.34)!important;outline-offset:2px}
@media(max-width:900px){.block-container{padding-left:1rem!important;padding-right:1rem!important}.hero{padding:1.65rem!important}}
@media(max-width:600px){.block-container{padding-top:.75rem!important}.hero{border-radius:17px!important;padding:1.35rem!important}.hero h1{font-size:2rem!important}.section-title{font-size:1.2rem!important}[data-testid="stMetric"]{padding:11px!important}}


/* Modern product refinement: typography, surfaces, motion and responsive spacing */
html,body,[class*="css"]{font-family:"DM Sans","Inter",system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif!important}
h1,h2,h3,h4,[data-testid="stMetricValue"]{font-family:"Manrope","DM Sans",sans-serif!important}
[data-testid="stMain"]{background-image:radial-gradient(ellipse at 5% 18%,rgba(139,124,246,.045),transparent 28%)}
.product-topbar{
  position:relative;display:flex;align-items:center;justify-content:space-between;gap:14px;
  overflow:hidden;padding:11px 15px;margin:0 0 15px;border:1px solid rgba(218,228,240,.92);
  border-radius:16px;background:rgba(255,255,255,.78);
  box-shadow:0 8px 24px rgba(18,38,63,.045);backdrop-filter:blur(18px)
}
.product-topbar:after{content:"";position:absolute;right:-45px;top:-85px;width:180px;height:180px;border-radius:50%;background:radial-gradient(circle,rgba(139,124,246,.12),transparent 68%);pointer-events:none}
.product-topbar__left{display:flex;align-items:center;gap:11px;min-width:0}
.product-topbar__mark{display:grid;place-items:center;width:34px;height:34px;flex:0 0 34px;border-radius:11px;color:#fff;font-size:18px;font-weight:800;background:linear-gradient(145deg,#8B7CF6,#8B7CF699);box-shadow:0 5px 14px rgba(139,124,246,.22)}
.product-topbar__identity{display:flex;flex-direction:column;gap:2px;min-width:0}
.product-topbar__identity strong{font-size:.72rem;letter-spacing:.1em;color:#182b43;line-height:1.2}
.product-topbar__identity small{font-size:.62rem;letter-spacing:.105em;text-transform:uppercase;color:#8290a3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.product-topbar__right{display:flex;align-items:center;gap:10px;z-index:1}
.product-topbar__tag{display:inline-flex;align-items:center;gap:7px;border:1px solid rgba(139,124,246,.2);border-radius:999px;padding:6px 10px;background:rgba(139,124,246,.07);font-size:.61rem;font-weight:800;letter-spacing:.1em;color:#3d526b;white-space:nowrap}
.product-topbar__dot{width:6px;height:6px;border-radius:50%;background:#8B7CF6;box-shadow:0 0 0 4px rgba(139,124,246,.12)}
.product-topbar__index{font-size:.62rem;font-weight:800;letter-spacing:.1em;color:#8a97a8;white-space:nowrap}
.hero{transition:box-shadow .22s ease,transform .22s ease}
.hero:hover{box-shadow:0 25px 62px rgba(17,31,53,.21)!important}
.hero h1{font-family:"Manrope","DM Sans",sans-serif!important}
.hero .chips span,.hero .hero-chip{backdrop-filter:blur(10px);transition:background .16s ease,border-color .16s ease,transform .16s ease}
.hero .chips span:hover,.hero .hero-chip:hover{background:rgba(255,255,255,.16);border-color:rgba(255,255,255,.36);transform:translateY(-1px)}
.section-title{font-family:"Manrope","DM Sans",sans-serif!important}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:17px!important;border-color:#e1e8f1!important;background:rgba(255,255,255,.7)!important}
[data-testid="stForm"]{padding:16px 17px!important;border:1px solid #e2e9f1!important;border-radius:17px!important;background:rgba(255,255,255,.76)!important;box-shadow:0 7px 22px rgba(22,42,70,.035)!important}
[data-testid="stPlotlyChart"]{transition:transform .18s ease,box-shadow .18s ease}
[data-testid="stPlotlyChart"]:hover{transform:translateY(-1px);box-shadow:0 13px 28px rgba(22,42,70,.075)!important}
[data-testid="stDataFrame"]{overflow:hidden}
[data-testid="stDataFrame"] iframe{border-radius:11px}
[data-testid="stTabs"] button[role="tab"]{transition:color .16s ease,background .16s ease}
[data-testid="stTabs"] button[role="tab"]:hover{background:rgba(139,124,246,.055)}
[data-testid="stExpander"] summary{font-weight:650}
.stButton>button,.stDownloadButton>button{letter-spacing:.005em}
.stButton>button:active,.stDownloadButton>button:active{transform:translateY(1px) scale(.995)}
[data-testid="stFileUploader"] section{border-radius:14px;border-color:#d7e2ed;background:rgba(255,255,255,.72)}
[data-testid="stAlert"]{box-shadow:0 4px 14px rgba(22,42,70,.035)}
[data-testid="stCaptionContainer"] p{letter-spacing:.005em}
@media(max-width:760px){
 .product-topbar{align-items:flex-start;padding:10px 11px}
 .product-topbar__right{flex-direction:column;align-items:flex-end;gap:5px}
 .product-topbar__index{font-size:.55rem}
 .product-topbar__tag{font-size:.55rem;padding:5px 8px}
 .product-topbar__identity small{max-width:180px}
}
@media(prefers-reduced-motion:reduce){
 *,*::before,*::after{scroll-behavior:auto!important;transition:none!important;animation:none!important}
}


/* GradeHelperAI-inspired premium product experience */
:root{
  --gh-navy:#123B70;
  --gh-blue:#2878D0;
  --gh-blue-deep:#1E5FA8;
  --gh-gold:#F4A62A;
  --gh-ink:#26384D;
  --gh-muted:#697B90;
  --gh-line:#E3EBF4;
  --gh-canvas:#F4F7FB;
}
html,body,[class*="css"]{font-family:"DM Sans",Inter,Arial,sans-serif!important}
h1,h2,h3,h4,[data-testid="stMarkdownContainer"] h1,[data-testid="stMarkdownContainer"] h2,[data-testid="stMarkdownContainer"] h3{font-family:"Manrope","DM Sans",sans-serif!important;letter-spacing:-.025em}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
  background:radial-gradient(ellipse at 92% 0%,rgba(40,120,208,.055),transparent 30%),linear-gradient(180deg,#F8FBFF 0%,var(--gh-canvas) 100%)!important;
  color:var(--gh-ink)!important;
}
[data-testid="stHeader"]{background:rgba(248,251,255,.88)!important;border-bottom:1px solid rgba(227,235,244,.72)!important;backdrop-filter:blur(14px)}
.block-container{max-width:1560px!important;padding:1.25rem clamp(1rem,2.2vw,2.15rem) 3.2rem!important}
[data-testid="stSidebar"]{
  background:#FFFFFF!important;
  border-right:1px solid var(--gh-line)!important;
  box-shadow:8px 0 24px rgba(18,59,112,.035)!important;
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{background:#FFFFFF!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li{
  color:var(--gh-ink)!important;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:var(--gh-muted)!important}
[data-testid="stSidebar"] hr{border-color:var(--gh-line)!important}
[data-testid="stSidebar"] .product-brand{
  background:linear-gradient(135deg,#FFFFFF 0%,#F4F8FD 100%)!important;
  border:1px solid var(--gh-line)!important;
  border-radius:16px!important;
  box-shadow:0 8px 22px rgba(18,59,112,.055)!important;
}
[data-testid="stSidebar"] .product-mark{
  background:linear-gradient(145deg,var(--gh-blue),var(--gh-navy))!important;
  color:#FFFFFF!important;
  box-shadow:0 7px 18px rgba(40,120,208,.22)!important;
}
[data-testid="stSidebar"] .product-copy strong{color:var(--gh-navy)!important;font-family:"Manrope","DM Sans",sans-serif!important}
[data-testid="stSidebar"] .product-copy span{color:var(--gh-muted)!important}
[data-testid="stSidebar"] .product-index{color:var(--gh-blue)!important;border-left-color:var(--gh-line)!important}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]{gap:5px!important}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label{
  width:100%!important;
  padding:9px 11px!important;
  margin:1px 0!important;
  border:1px solid transparent!important;
  border-radius:11px!important;
  background:transparent!important;
  transition:background .16s ease,border-color .16s ease,transform .16s ease!important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label:hover{
  background:#F4F8FD!important;border-color:#E5EEF8!important;transform:translateX(1px)
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label:has(input:checked){
  background:#EAF3FF!important;
  border-color:#D7E8FA!important;
  box-shadow:inset 3px 0 0 var(--gh-blue)!important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{color:#52677F!important;font-size:.84rem!important;font-weight:620!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p{color:var(--gh-navy)!important;font-weight:760!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div{
  background:#FFFFFF!important;border:1px solid #DCE6F0!important;border-radius:10px!important;color:var(--gh-ink)!important
}
[data-testid="stSidebar"] .stButton>button,
[data-testid="stSidebar"] .stDownloadButton>button{
  background:#F1F6FC!important;color:var(--gh-navy)!important;border:1px solid #D7E5F4!important;border-radius:11px!important;font-weight:700!important
}
[data-testid="stSidebar"] .stButton>button:hover,
[data-testid="stSidebar"] .stDownloadButton>button:hover{
  background:#E6F1FD!important;border-color:#BFD7F1!important;box-shadow:0 6px 16px rgba(40,120,208,.10)!important
}
.hero{
  position:relative!important;isolation:isolate!important;overflow:hidden!important;
  border:1px solid rgba(255,255,255,.22)!important;border-radius:24px!important;
  padding:2.15rem 2.35rem!important;margin-bottom:1.15rem!important;
  background:radial-gradient(circle at 88% 18%,rgba(244,166,42,.22),transparent 24%),linear-gradient(118deg,#123B70 0%,#1D5794 66%,#2878D0 115%)!important;
  box-shadow:0 18px 42px rgba(18,59,112,.15)!important;
}
.hero .eyebrow{color:#F8D99F!important;font-weight:800!important;letter-spacing:.16em!important}
.hero h1{font-family:"Manrope","DM Sans",sans-serif!important;color:#FFFFFF!important;letter-spacing:-.045em!important;line-height:1.08!important}
.hero p{color:#E5EFFA!important;line-height:1.68!important}
.hero .chips span,.hero .hero-chip{border-color:rgba(255,255,255,.25)!important;background:rgba(255,255,255,.09)!important;backdrop-filter:blur(10px)}
.product-topbar{
  background:rgba(255,255,255,.94)!important;border:1px solid var(--gh-line)!important;border-radius:15px!important;
  box-shadow:0 7px 20px rgba(18,59,112,.045)!important;
}
.product-topbar__mark{background:linear-gradient(145deg,var(--gh-blue),var(--gh-navy))!important;color:#FFFFFF!important}
.product-topbar__identity strong{color:var(--gh-navy)!important}
.product-topbar__identity small{color:var(--gh-muted)!important}
.section-kicker,.kicker{color:var(--gh-blue)!important;letter-spacing:.14em!important}
.section-title{font-family:"Manrope","DM Sans",sans-serif!important;color:var(--gh-navy)!important}
.section-copy{color:var(--gh-muted)!important}
[data-testid="stMetric"]{
  background:#FFFFFF!important;border:1px solid var(--gh-line)!important;border-radius:17px!important;
  padding:15px 17px!important;box-shadow:0 5px 17px rgba(18,59,112,.045)!important;
  transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease!important;
}
[data-testid="stMetric"]:hover{
  transform:translateY(-2px);border-color:#C9DDF2!important;box-shadow:0 12px 26px rgba(18,59,112,.085)!important
}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] p{color:var(--gh-muted)!important;font-weight:650!important}
[data-testid="stMetricValue"]{color:var(--gh-navy)!important;font-family:"Manrope","DM Sans",sans-serif!important;font-weight:800!important}
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"],[data-testid="stTable"]{
  background:#FFFFFF!important;border:1px solid var(--gh-line)!important;border-radius:16px!important;
  box-shadow:0 5px 18px rgba(18,59,112,.035)!important;
}
[data-testid="stTabs"] [data-baseweb="tab-list"]{
  gap:6px!important;padding:5px!important;background:#EAF1F8!important;border:0!important;border-radius:13px!important
}
[data-testid="stTabs"] button[role="tab"]{
  border:0!important;border-radius:9px!important;padding:.62rem .95rem!important;
  color:#60758C!important;font-weight:680!important;transition:background .16s ease,color .16s ease!important
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{
  background:#FFFFFF!important;color:var(--gh-navy)!important;box-shadow:0 2px 8px rgba(18,59,112,.09)!important
}
.stButton>button,.stDownloadButton>button{
  min-height:2.55rem!important;border-radius:11px!important;font-weight:700!important;
  border:1px solid #D5E4F3!important;background:#F1F6FC!important;color:var(--gh-navy)!important;
  transition:transform .16s ease,box-shadow .16s ease,background .16s ease!important
}
.stButton>button[kind="primary"],.stButton>button[data-testid="stBaseButton-primary"]{
  background:linear-gradient(110deg,#2878D0,#1F5FA8)!important;color:#FFFFFF!important;border:0!important;
  box-shadow:0 7px 18px rgba(40,120,208,.19)!important
}
.stButton>button:hover,.stDownloadButton>button:hover{
  transform:translateY(-1px)!important;box-shadow:0 8px 19px rgba(18,59,112,.12)!important;border-color:#BFD6EE!important
}
.stButton>button[kind="primary"]:hover,.stButton>button[data-testid="stBaseButton-primary"]:hover{
  background:linear-gradient(110deg,#1F6CBF,#174F91)!important;color:#FFFFFF!important
}
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,[data-baseweb="select"]>div{
  border-radius:10px!important;border-color:#D9E4EF!important;background:#FFFFFF!important
}
[data-testid="stTextInput"] input:focus,[data-testid="stTextArea"] textarea:focus,[data-testid="stNumberInput"] input:focus{
  border-color:var(--gh-blue)!important;box-shadow:0 0 0 3px rgba(40,120,208,.12)!important
}
div[data-testid="stExpander"],[data-testid="stForm"]{
  background:#FFFFFF!important;border:1px solid var(--gh-line)!important;border-radius:14px!important
}
.notice,.callout{
  border:1px solid #D7E7F7!important;background:#EEF6FF!important;color:#31516F!important;border-radius:13px!important
}
.footer{border-top:1px solid var(--gh-line)!important;color:var(--gh-muted)!important}
button:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid rgba(40,120,208,.30)!important;outline-offset:2px}
@media(max-width:900px){
  .block-container{padding-left:1rem!important;padding-right:1rem!important}
  .hero{padding:1.55rem!important;border-radius:18px!important}
}
@media(max-width:600px){
  .block-container{padding-top:.8rem!important}
  .hero h1{font-size:1.95rem!important}
  .section-title{font-size:1.2rem!important}
  [data-testid="stMetric"]{padding:11px!important}
  [data-testid="stTabs"] [data-baseweb="tab-list"]{overflow-x:auto!important}
}
@media(prefers-reduced-motion:reduce){
  *,*::before,*::after{scroll-behavior:auto!important;transition:none!important;animation:none!important}
}


/* Accessibility contrast repair: keep every label readable on the light workspace. */
:root{
  --gh-ink:#1f2f43;
  --gh-muted:#53657a;
  --gh-subtle:#5d6f83;
}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
  color:#26384d!important;
}
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] *,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{
  color:#53657a!important;
  opacity:1!important;
  filter:none!important;
}
[data-testid="stSidebar"]{
  background:#ffffff!important;
  color:#26384d!important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] a,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] label p,
[data-testid="stSidebar"] [data-testid="stRadio"] label p,
[data-testid="stSidebar"] [data-testid="stSlider"] label,
[data-testid="stSidebar"] [data-testid="stNumberInput"] label,
[data-testid="stSidebar"] [data-testid="stSelectbox"] label,
[data-testid="stSidebar"] [data-testid="stTextInput"] label{
  color:#33465c!important;
  opacity:1!important;
}
[data-testid="stSidebar"] .product-copy strong{
  color:#123b70!important;
}
[data-testid="stSidebar"] .product-copy span{
  color:#53657a!important;
  opacity:1!important;
}
[data-testid="stSidebar"] .product-index{
  color:#2878d0!important;
}
[data-testid="stSidebar"] .product-mark{
  color:#ffffff!important;
}
[data-testid="stSidebar"] [data-baseweb="select"]>div{
  background:#ffffff!important;
  border-color:#d6e1ec!important;
  color:#26384d!important;
}
[data-testid="stSidebar"] [data-baseweb="select"] *{
  color:#26384d!important;
}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea{
  color:#26384d!important;
  -webkit-text-fill-color:#26384d!important;
}
[data-testid="stSidebar"] input::placeholder,
[data-testid="stSidebar"] textarea::placeholder{
  color:#718096!important;
  -webkit-text-fill-color:#718096!important;
  opacity:1!important;
}
/* Primary actions always use white text on a saturated blue surface. */
.stButton>button[kind="primary"],
.stButton>button[data-testid*="primary"],
.stFormSubmitButton>button[kind="primary"],
.stFormSubmitButton>button[data-testid*="primary"],
[data-testid="stBaseButton-primary"],
button[data-testid*="BaseButton-primary"],
[data-testid="stSidebar"] .stButton>button[kind="primary"],
[data-testid="stSidebar"] .stButton>button[data-testid*="primary"]{
  background:linear-gradient(110deg,#2878d0,#174f91)!important;
  color:#ffffff!important;
  -webkit-text-fill-color:#ffffff!important;
  border:1px solid transparent!important;
  font-weight:750!important;
}
.stButton>button[kind="primary"] *,
.stButton>button[data-testid*="primary"] *,
.stFormSubmitButton>button[kind="primary"] *,
[data-testid="stBaseButton-primary"] *,
button[data-testid*="BaseButton-primary"] *{
  color:inherit!important;
  -webkit-text-fill-color:inherit!important;
}
.stButton>button[kind="primary"]:hover,
.stButton>button[data-testid*="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover{
  background:linear-gradient(110deg,#1f6bbd,#123f78)!important;
  color:#ffffff!important;
}
/* Secondary buttons remain pale with dark, readable labels. */
.stButton>button:not([kind="primary"]):not([data-testid*="primary"]),
.stDownloadButton>button,
.stFormSubmitButton>button:not([kind="primary"]):not([data-testid*="primary"]){
  color:#23466b!important;
  -webkit-text-fill-color:#23466b!important;
}
.stButton>button:not([kind="primary"]):not([data-testid*="primary"]) *,
.stDownloadButton>button *,
.stFormSubmitButton>button:not([kind="primary"]):not([data-testid*="primary"]) *{
  color:inherit!important;
  -webkit-text-fill-color:inherit!important;
}
/* Form values, placeholders, dropdowns, radios and checkboxes. */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input,
[data-baseweb="select"]>div{
  color:#26384d!important;
  -webkit-text-fill-color:#26384d!important;
  opacity:1!important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder,
[data-testid="stNumberInput"] input::placeholder{
  color:#718096!important;
  -webkit-text-fill-color:#718096!important;
  opacity:1!important;
}
[data-testid="stRadio"] label,
[data-testid="stRadio"] label p,
[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] label p,
[data-testid="stSelectbox"] label,
[data-testid="stMultiSelect"] label,
[data-testid="stSlider"] label,
[data-testid="stNumberInput"] label,
[data-testid="stTextInput"] label,
[data-testid="stTextArea"] label{
  color:#33465c!important;
  opacity:1!important;
}
/* Tables and dataframe cells use dark text on light surfaces. */
[data-testid="stDataFrame"],
[data-testid="stTable"]{
  color:#26384d!important;
  --gdg-text-dark:#26384d;
  --gdg-text-medium:#53657a;
  --gdg-bg-cell:#ffffff;
  --gdg-bg-header:#edf3f9;
  --gdg-accent-color:#2878d0;
}
/* Alerts, expanders and code blocks have explicit foreground colours. */
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] *{
  color:#33465c!important;
  opacity:1!important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary *{
  color:#26384d!important;
}
[data-testid="stCode"] pre,
[data-testid="stCode"] code{
  color:#e7eff8!important;
}
[data-testid="stMarkdownContainer"] a{
  color:#1f65ad!important;
  text-decoration-color:rgba(31,101,173,.45);
}
[data-testid="stMarkdownContainer"] a:hover{
  color:#12477f!important;
}
[data-testid="stTabs"] button[role="tab"]{
  color:#53657a!important;
  opacity:1!important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{
  color:#123b70!important;
}


/* Final portfolio accessibility layer: explicit light-surface contrast for Streamlit widgets. */
:root{color-scheme:light}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{color:#26384D!important}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,[data-testid="stMain"] [data-testid="stMarkdownContainer"] li,[data-testid="stMain"] [data-testid="stWidgetLabel"],[data-testid="stMain"] [data-testid="stCaptionContainer"],[data-testid="stMain"] [data-testid="stCaptionContainer"] *,[data-testid="stMain"] label{color:#33465C!important;opacity:1!important}
[data-testid="stMain"] .hero h1,[data-testid="stMain"] .hero h2,[data-testid="stMain"] .hero h3,[data-testid="stMain"] .hero p,[data-testid="stMain"] .hero span,[data-testid="stMain"] .hero strong,[data-testid="stMain"] .hero small{color:#FFFFFF!important}
[data-testid="stSidebar"],[data-testid="stSidebar"] [data-testid="stSidebarContent"]{background:#FFFFFF!important;color:#26384D!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,[data-testid="stSidebar"] [data-testid="stWidgetLabel"],[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,[data-testid="stSidebar"] label,[data-testid="stSidebar"] label *,[data-testid="stSidebar"] [data-testid="stCaptionContainer"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:#33465C!important;opacity:1!important}
[data-baseweb="select"]>div{background:#FFFFFF!important;color:#26384D!important;border-color:#D6E1EC!important}
[data-baseweb="select"] input,[data-baseweb="select"] [role="combobox"],[data-baseweb="select"] span,[data-baseweb="select"] div{color:#26384D!important;-webkit-text-fill-color:#26384D!important;opacity:1!important}
[data-baseweb="select"] svg{fill:#53657A!important;color:#53657A!important}
[data-baseweb="popover"],[data-baseweb="popover"]>div,[data-baseweb="menu"],[role="listbox"]{background:#FFFFFF!important;color:#26384D!important}
[role="option"],[role="listbox"] [role="option"]{background:#FFFFFF!important;color:#26384D!important;-webkit-text-fill-color:#26384D!important;opacity:1!important}
[role="option"]:hover,[role="option"][aria-selected="true"],[role="option"][data-highlighted="true"]{background:#EAF3FF!important;color:#123B70!important;-webkit-text-fill-color:#123B70!important}
[role="option"] *{color:inherit!important;-webkit-text-fill-color:inherit!important}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input{background:#FFFFFF!important;color:#26384D!important;-webkit-text-fill-color:#26384D!important;border-color:#D6E1EC!important}
[data-testid="stTextInput"] input::placeholder,[data-testid="stNumberInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#718096!important;-webkit-text-fill-color:#718096!important;opacity:1!important}
[data-testid="stAlert"],[data-testid="stAlert"]>div{background:#EEF6FF!important;color:#24425E!important;border-color:#CFE0F2!important}
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],[data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#24425E!important;-webkit-text-fill-color:#24425E!important;opacity:1!important}
.notice,.callout{background:#EEF6FF!important;color:#31516F!important;border:1px solid #D7E7F7!important}.notice *,.callout *{color:#31516F!important;opacity:1!important}
[data-testid="stExpander"],[data-testid="stExpander"] details,[data-testid="stForm"]{background:#FFFFFF!important;color:#26384D!important}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *,[data-testid="stExpander"] [data-testid="stMarkdownContainer"],[data-testid="stExpander"] [data-testid="stMarkdownContainer"] *{color:#26384D!important;opacity:1!important}
.stButton>button[kind="primary"],.stButton>button[data-testid*="primary"],.stFormSubmitButton>button[kind="primary"],[data-testid="stBaseButton-primary"]{background:#2878D0!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;border-color:#2878D0!important}
.stButton>button:not([kind="primary"]),.stDownloadButton>button,.stFormSubmitButton>button:not([kind="primary"]){background:#F1F6FC!important;color:#23466B!important;-webkit-text-fill-color:#23466B!important;border-color:#D5E4F3!important}
.stButton>button:disabled,.stDownloadButton>button:disabled{background:#F1F4F7!important;color:#718096!important;-webkit-text-fill-color:#718096!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{--gdg-text-dark:#26384D;--gdg-text-medium:#53657A;--gdg-bg-cell:#FFFFFF;--gdg-bg-header:#EDF3F9;--gdg-accent-color:#2878D0}


/* Portfolio-wide accessibility repair: explicit contrast for Streamlit and BaseWeb widgets. */
:root { color-scheme: light; --portfolio-ink:#26384D; --portfolio-muted:#53657A; --portfolio-border:#D9E4EF; }
html,body,[data-testid="stAppViewContainer"],[data-testid="stMain"],.stApp{color:var(--portfolio-ink)!important}
[data-testid="stMarkdownContainer"],[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li,[data-testid="stWidgetLabel"],[data-testid="stWidgetLabel"] *,[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p,[data-testid="stMetricLabel"],[data-testid="stMetricValue"],label{color:var(--portfolio-ink)!important;opacity:1!important}
.hero,.hero *{color:#FFFFFF}.hero p{color:#E5EFFA!important}.hero .eyebrow{color:#F8D99F!important}
[data-testid="stSidebar"],[data-testid="stSidebar"] [data-testid="stSidebarContent"]{background:#FFFFFF!important;color:var(--portfolio-ink)!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,[data-testid="stSidebar"] [data-testid="stWidgetLabel"],[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,[data-testid="stSidebar"] label,[data-testid="stSidebar"] label *,[data-testid="stSidebar"] [data-testid="stCaptionContainer"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:var(--portfolio-ink)!important;opacity:1!important}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:var(--portfolio-muted)!important}
[data-testid="stSidebar"] .product-copy strong{color:#123B70!important}[data-testid="stSidebar"] .product-copy span{color:#53657A!important}[data-testid="stSidebar"] .product-index{color:#2878D0!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{color:#33465C!important}[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p{color:#123B70!important}
[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div,[data-baseweb="select"]>div{background:#FFFFFF!important;color:var(--portfolio-ink)!important;border-color:var(--portfolio-border)!important}
[data-testid="stSelectbox"] [data-baseweb="select"] *,[data-testid="stMultiSelect"] [data-baseweb="select"] *,[data-baseweb="select"] input,[data-baseweb="select"] [role="combobox"]{color:var(--portfolio-ink)!important;-webkit-text-fill-color:var(--portfolio-ink)!important}
[data-baseweb="popover"],[data-baseweb="popover"]>div,[data-baseweb="menu"],ul[role="listbox"]{background:#FFFFFF!important;color:var(--portfolio-ink)!important}
[data-baseweb="popover"] *,[data-baseweb="menu"] *,[role="listbox"] *,[role="option"]{color:var(--portfolio-ink)!important;-webkit-text-fill-color:var(--portfolio-ink)!important}
[role="option"]:hover,[role="option"][aria-selected="true"]{background:#EAF3FF!important;color:#123B70!important}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input{background:#FFFFFF!important;color:var(--portfolio-ink)!important;-webkit-text-fill-color:var(--portfolio-ink)!important;border-color:var(--portfolio-border)!important}
[data-testid="stTextInput"] input::placeholder,[data-testid="stNumberInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#718096!important;-webkit-text-fill-color:#718096!important;opacity:1!important}
[data-testid="stAlert"]{background:#EEF6FF!important;border:1px solid #CFE0F2!important;color:#294967!important}
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],[data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#294967!important;-webkit-text-fill-color:#294967!important;opacity:1!important}
.notice,.callout{background:#EEF6FF!important;color:#294967!important;border:1px solid #CFE0F2!important}.notice *,.callout *{color:#294967!important}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button{background:#F1F6FC!important;color:#123B70!important;-webkit-text-fill-color:#123B70!important;border:1px solid #D5E4F3!important}
.stButton>button[kind="primary"],.stButton>button[data-testid*="primary"],.stFormSubmitButton>button[kind="primary"],[data-testid="stBaseButton-primary"]{background:#2878D0!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;border-color:#2878D0!important}
.stButton>button:disabled,.stDownloadButton>button:disabled{background:#F1F4F7!important;color:#7A8796!important;-webkit-text-fill-color:#7A8796!important}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *,[data-testid="stTabs"] button[role="tab"]{color:#33465C!important;opacity:1!important}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:#123B70!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{--gdg-text-dark:#26384D;--gdg-text-medium:#53657A;--gdg-bg-cell:#FFFFFF;--gdg-bg-header:#EDF3F9;--gdg-accent-color:#2878D0}
[data-testid="stCode"] pre,[data-testid="stCode"] code{background:#14243A!important;color:#E7EFF8!important}


/* PORTFOLIO_PRIMARY_BUTTON_CONTRAST_V2: final accessibility guard. */
/* Streamlit form-submit buttons may not be nested
   under .stButton, so target primary buttons globally rather than by wrapper. */
button[kind="primary"],
button[data-testid*="primary"],
[data-testid="stBaseButton-primary"] {
  background: #2878D0 !important;
  background-image: linear-gradient(110deg, #2878D0, #174F91) !important;
  color: #FFFFFF !important;
  -webkit-text-fill-color: #FFFFFF !important;
  border: 1px solid #2878D0 !important;
}
/* Form-submit buttons use a different kind and also match the secondary
   button selector above, so include the wrapper for equal-or-higher specificity. */
.stFormSubmitButton>button[kind="primaryFormSubmit"],
.stFormSubmitButton>button[data-testid*="primaryFormSubmit"],
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"],
[data-testid="stBaseButton-primaryFormSubmit"] {
  background: #2878D0 !important;
  background-image: linear-gradient(110deg, #2878D0, #174F91) !important;
  color: #FFFFFF !important;
  -webkit-text-fill-color: #FFFFFF !important;
  border: 1px solid #2878D0 !important;
}
button[kind="primary"] *,
button[data-testid*="primary"] *,
[data-testid="stBaseButton-primary"] *,
.stFormSubmitButton>button[kind="primaryFormSubmit"] *,
.stFormSubmitButton>button[data-testid*="primaryFormSubmit"] *,
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"] *,
[data-testid="stBaseButton-primaryFormSubmit"] * {
  color: #FFFFFF !important;
  -webkit-text-fill-color: #FFFFFF !important;
}
button[kind="primary"]:hover,
button[data-testid*="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
.stFormSubmitButton>button[kind="primaryFormSubmit"]:hover,
.stFormSubmitButton>button[data-testid*="primaryFormSubmit"]:hover,
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover {
  background: #174F91 !important;
  background-image: linear-gradient(110deg, #1F6BBD, #123F78) !important;
  color: #FFFFFF !important;
  -webkit-text-fill-color: #FFFFFF !important;
}

</style>
    """,
    unsafe_allow_html=True,
)

store = RunStore()


def section(kicker: str, title: str, copy: str) -> None:
    st.markdown(
        f'<div class="section-kicker">{kicker}</div><div class="section-title">{title}</div>'
        f'<div class="section-copy">{copy}</div>',
        unsafe_allow_html=True,
    )


def read_uploaded_documents(files) -> list[LocalDocument]:
    documents = []
    for uploaded in files or []:
        suffix = uploaded.name.lower().rsplit(".", 1)[-1]
        if suffix == "pdf":
            reader = PdfReader(BytesIO(uploaded.getvalue()))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        else:
            text = uploaded.getvalue().decode("utf-8", errors="replace")
        if text.strip():
            documents.append(LocalDocument(name=uploaded.name, content=text[:150_000]))
    return documents


def render_report(report: ResearchReport) -> None:
    metrics = st.columns(4)
    metrics[0].metric("Source records", len(report.sources))
    metrics[1].metric("Evidence passages", len(report.evidence))
    metrics[2].metric("Traceable review items", len(report.claims))
    metrics[3].metric("Workflow score", f"{report.quality_score:.1f}/100")
    st.markdown("### Executive synthesis")
    st.write(report.executive_summary)
    if report.key_findings:
        st.markdown("### Evidence-linked findings")
        for finding in report.key_findings:
            st.markdown(f"- {finding}")
    st.markdown("### Source register")
    for source in report.sources:
        label = f"{source.source_id} · {source.title}"
        with st.expander(label):
            st.write(f"**Provider:** {source.provider}")
            st.write(f"**Type:** {source.source_type}")
            if source.year:
                st.write(f"**Year:** {source.year}")
            if source.authors:
                st.write("**Authors:** " + ", ".join(source.authors))
            if source.doi:
                st.write(f"**DOI:** https://doi.org/{source.doi}")
            if source.url:
                st.write(f"**URL:** {source.url}")
            if source.is_demo:
                st.warning("Synthetic demonstration record — not a real publication.")
            if source.abstract:
                st.write(source.abstract[:3500])
    st.markdown("### Evidence map")
    if report.evidence:
        evidence_frame = pd.DataFrame(
            [
                {
                    "Evidence": item.evidence_id,
                    "Source": item.source_id,
                    "Relevance": round(item.relevance_score, 3),
                    "Extracted passage": item.excerpt,
                }
                for item in report.evidence
            ]
        )
        st.dataframe(evidence_frame, use_container_width=True, hide_index=True)
    else:
        st.info("No extractable passages were returned for this run.")
    st.markdown("### Citation audit")
    st.json(report.citation_audit)
    for limitation in report.limitations:
        st.warning(limitation)
    st.download_button(
        "Download research report (JSON)",
        report.model_dump_json(indent=2),
        file_name=f"research-report-{report.run_id[:8]}.json",
        mime="application/json",
    )


with st.sidebar:
    st.markdown(
        """<div class="product-brand"><div class="product-mark">⌘</div><div class="product-copy"><strong>RESEARCH LAB</strong><span>MULTI-AGENT EVIDENCE INTELLIGENCE</span></div><div class="product-index">09</div></div>""",
        unsafe_allow_html=True,
    )
    st.caption("Multi-agent research & evidence intelligence")
    st.divider()
    page = st.radio(
        "Workspace",
        [
            "Research workspace",
            "Agent activity",
            "Evidence & citations",
            "Run history",
            "Governance & settings",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("EXECUTION MODES")
    st.markdown("**Demo:** deterministic synthetic records")
    st.markdown("**Live:** OpenAlex scholarly discovery")
    st.caption("No paid model key required for core workflows.")

st.markdown(
    """<div class="product-topbar">
      <div class="product-topbar__left">
        <span class="product-topbar__mark">⌘</span>
        <span class="product-topbar__identity">
          <strong>RESEARCH LAB</strong>
          <small>MULTI-AGENT EVIDENCE INTELLIGENCE</small>
        </span>
      </div>
      <div class="product-topbar__right">
        <span class="product-topbar__tag"><span class="product-topbar__dot"></span> INTERACTIVE WORKSPACE</span>
        <span class="product-topbar__index">PORTFOLIO / 09 OF 10</span>
      </div>
    </div>""",
    unsafe_allow_html=True,
)

st.markdown(
    """
    <section class="hero">
      <div class="eyebrow">AUTONOMOUS AGENT ORCHESTRATION · EVIDENCE INTELLIGENCE</div>
      <h1>Autonomous Research Lab</h1>
      <p>A coordinated research workspace for scholarly discovery, document analysis, evidence retrieval,
      critical review and citation auditing — with transparent provenance at every stage.</p>
      <div class="chips"><span>LangGraph agents</span><span>OpenAlex discovery</span><span>RAG retrieval</span>
      <span>Evidence traceability</span><span>Persistent research history</span></div>
    </section>
    """,
    unsafe_allow_html=True,
)

if page == "Research workspace":
    section(
        "01 / NEW RESEARCH RUN",
        "Start an evidence-led investigation",
        "Submit a focused research question, choose a discovery mode and optionally attach source documents.",
    )
    st.markdown(
        '<div class="notice"><strong>Research integrity:</strong> demo mode uses synthetic records only. '
        "Choose live mode for real OpenAlex metadata. Search relevance and citation-marker checks do not "
        "replace human appraisal.</div>",
        unsafe_allow_html=True,
    )
    with st.form("research_form"):
        question = st.text_area(
            "Research question",
            value="How can organisations evaluate retrieval-augmented generation systems for reliability?",
            height=100,
            max_chars=2000,
        )
        left, right = st.columns(2)
        mode_label = left.radio(
            "Discovery mode",
            ["Demo (synthetic)", "Live scholarly search (OpenAlex)"],
            horizontal=False,
        )
        max_sources = right.slider("Maximum scholarly sources", 3, 15, 8)
        uploaded_files = st.file_uploader(
            "Optional documents (PDF, TXT or Markdown)",
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
            help="Text is extracted locally. Original files are not stored in the research database.",
        )
        include_review = st.checkbox("Include critical review agent", value=True)
        submitted = st.form_submit_button(
            "Launch multi-agent research", type="primary", use_container_width=True
        )

    if submitted:
        try:
            documents = read_uploaded_documents(uploaded_files)
            request = ResearchRequest(
                question=question.strip(),
                mode="live" if mode_label.startswith("Live") else "demo",
                max_sources=max_sources,
                include_review=include_review,
                documents=documents,
            )
            with st.spinner(
                "Coordinating research planner, discovery, evidence, review and citation agents..."
            ):
                report = run_research(request, store=store)
            st.session_state["current_report"] = report
            st.success("Research workflow completed and archived.")
        except Exception as exc:
            st.error(f"Research run could not be completed: {exc}")

    report = st.session_state.get("current_report")
    if report:
        st.divider()
        section("02 / LATEST RESULT", "Research report", report.question)
        render_report(report)

elif page == "Agent activity":
    section(
        "02 / AGENT OBSERVABILITY",
        "Execution timeline",
        "Inspect the work performed by each specialist agent in the latest run.",
    )
    report = st.session_state.get("current_report")
    if report:
        frame = pd.DataFrame(
            [
                {
                    "Agent": event.agent,
                    "Status": event.status,
                    "Duration (ms)": event.duration_ms,
                    "Execution summary": event.summary,
                }
                for event in report.agent_events
            ]
        )
        st.dataframe(frame, use_container_width=True, hide_index=True)
        if not frame.empty:
            chart = px.bar(
                frame,
                x="Agent",
                y="Duration (ms)",
                color="Status",
                title="Agent execution time",
                color_discrete_sequence=["#0d9488", "#d79a32", "#c84c55"],
            )
            chart.update_layout(template="portfolio_modern", height=350, xaxis_title=None)
            st.plotly_chart(chart, use_container_width=True)
    else:
        st.info("Run a research workflow to populate the agent timeline.")

elif page == "Evidence & citations":
    section(
        "03 / EVIDENCE GOVERNANCE",
        "Traceability and citation integrity",
        "Review how each finding maps to retrieved evidence and source records.",
    )
    report = st.session_state.get("current_report")
    if report:
        st.json(report.citation_audit)
        for claim in report.claims:
            with st.expander(f"{claim.claim_id} · {claim.traceability_status}"):
                st.write(claim.text)
                st.caption("Evidence IDs: " + ", ".join(claim.evidence_ids))
                st.write(claim.reviewer_note)
        for item in report.evidence:
            with st.expander(
                f"{item.evidence_id} · {item.source_id} · relevance {item.relevance_score:.3f}"
            ):
                st.write(item.excerpt)
    else:
        st.info("No evidence map is available yet.")

elif page == "Run history":
    section(
        "04 / PERSISTENT ARCHIVE",
        "Previous research runs",
        "Research reports and agent events remain available after application restarts.",
    )
    history = store.list_runs(limit=100)
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True, hide_index=True)
        selected = st.selectbox("Load a saved run", [row["run_id"] for row in history])
        if st.button("Load selected report", type="primary"):
            loaded = store.get_report(selected)
            if loaded:
                st.session_state["current_report"] = loaded
                st.success("Saved report loaded. Open Research workspace to inspect it.")
    else:
        st.info("No saved research runs yet.")

else:
    section(
        "05 / GOVERNANCE",
        "Configuration and responsible use",
        "Understand the system's operating modes, privacy boundaries and interpretation limits.",
    )
    st.markdown("#### Operating modes")
    st.write(
        "**Demo mode** uses a fixed synthetic corpus for repeatable interface and workflow testing. "
        "It does not produce real research findings."
    )
    st.write(
        "**Live mode** searches OpenAlex for scholarly metadata and available abstracts. "
        "The service may return incomplete records or no abstracts."
    )
    st.markdown("#### Optional model provider")
    st.write(
        "The default local synthesis provider is deterministic and free to run. Optional OpenAI "
        "synthesis can be enabled with AI_PROVIDER, OPENAI_API_KEY and OPENAI_MODEL environment variables."
    )
    st.markdown("#### Data handling")
    st.write(
        "Uploaded PDF, TXT and Markdown files are extracted in memory. Original uploaded files are "
        "not saved by this application. The database stores source metadata and selected text excerpts. "
        "If an external model provider is enabled, retrieved excerpts may be sent to that provider."
    )
    st.markdown("#### Important limitations")
    st.write("- Search ranking is not a systematic-review search strategy or quality appraisal.")
    st.write("- Source-marker validation does not prove that a source supports a statement.")
    st.write("- Local documents are user-provided and are not independently authenticated.")
    st.write("- Model-generated text may be incomplete or incorrect; review it against original sources.")
    st.write("- Do not upload confidential or personally identifiable information without appropriate approval.")
    st.markdown("#### Technical documentation")
    st.markdown(
        "[Architecture](https://github.com/trevorsixey-svg/autonomous-multi-agent-ai-research-lab/blob/main/docs/architecture.md) · "
        "[Agent workflow](https://github.com/trevorsixey-svg/autonomous-multi-agent-ai-research-lab/blob/main/docs/agent-workflow.md) · "
        "[Responsible use](https://github.com/trevorsixey-svg/autonomous-multi-agent-ai-research-lab/blob/main/docs/responsible-use.md)"
    )

st.markdown(
    '<div class="footer"><strong>AUTONOMOUS RESEARCH LAB</strong> · Multi-agent research and evidence intelligence · v1.0.0<br>'
    "Transparent provenance · Human review · Reproducible workflows</div>",
    unsafe_allow_html=True,
)
