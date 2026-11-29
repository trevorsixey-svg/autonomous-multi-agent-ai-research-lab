"""Streamlit interface for the Autonomous Research Lab."""

from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st
from pypdf import PdfReader

from research_lab.models import LocalDocument, ResearchReport, ResearchRequest
from research_lab.orchestrator import run_research
from research_lab.storage import RunStore

st.set_page_config(
    page_title="Autonomous Research Lab",
    page_icon="⌘",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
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
    st.markdown("## ⌘ AUTONOMOUS RESEARCH LAB")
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
            chart.update_layout(template="plotly_white", height=350, xaxis_title=None)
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
