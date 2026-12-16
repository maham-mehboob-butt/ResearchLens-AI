"""
ResearchLens AI — Module 02: Paper Intelligence.
Deep single-paper interrogation: research questions, methodology, findings,
limitations, key concepts, and page-referenced verbatim evidence.
"""

import html
import json
import streamlit as st
import plotly.graph_objects as go

from ui.theme import apply_theme
from ui.assets import get_icon, PAGE_FAVICON_SVG
from ui.components import (
    render_sidebar,
    page_header,
    section_header,
    status_badge,
    empty_state,
    render_html,
)
from services.storage import init_workspace_state, save_paper_analysis
from services.ai_engine import analyze_single_paper, ask_paper_question, AIEngineError


# ==================================================
# PAGE CONFIGURATION & THEME
# ==================================================

st.set_page_config(
    page_title="Paper Intelligence | ResearchLens AI",
    page_icon=PAGE_FAVICON_SVG,
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_theme()
init_workspace_state()
render_sidebar()


# ==================================================
# PAGE HEADER
# ==================================================

page_header(
    eyebrow="MODULE 02 // SINGLE-MANUSCRIPT INTERROGATION",
    title="Paper Intelligence",
    description=(
        "Deconstruct individual scholarly manuscripts into structured research questions, "
        "methodological architectures, empirical findings, and page-grounded evidence."
    ),
    banner_variant="intelligence",
)

papers = st.session_state.get("research_papers", [])
analyses = st.session_state.get("paper_analyses", {})

if not papers:
    empty_state(
        title="No Manuscripts Available for Interrogation",
        description=(
            "Your Research Library is currently empty. Upload academic PDFs first to run "
            "structured AI synthesis."
        ),
        icon_name="library",
    )
    if st.button("Go to Research Library", type="primary"):
        st.switch_page("pages/1_Research_Library.py")
    st.stop()


# ==================================================
# 01. MANUSCRIPT SELECTOR & SYNTHESIS TRIGGER
# ==================================================

section_header(
    "01",
    "Select Manuscript",
    "Choose an indexed publication to inspect existing intelligence or generate a new synthesis.",
)

paper_map = {p["id"]: p for p in papers}
paper_ids = list(paper_map.keys())

preselected_id = st.session_state.get("selected_paper_id")
default_index = paper_ids.index(preselected_id) if preselected_id in paper_ids else 0

sel_col, btn_col = st.columns([2.8, 1.2], gap="medium")

with sel_col:
    selected_id = st.selectbox(
        "Target Publication",
        options=paper_ids,
        index=default_index,
        format_func=lambda pid: (
            f"{paper_map[pid].get('title') or paper_map[pid].get('name')} "
            f"({paper_map[pid].get('page_count', 0)} pp)"
        ),
        label_visibility="collapsed",
    )
    st.session_state["selected_paper_id"] = selected_id

active_paper = paper_map[selected_id]
active_analysis = analyses.get(selected_id)

with btn_col:
    action_label = "Re-Synthesize Manuscript" if active_analysis else "Run Deep Synthesis"
    if st.button(action_label, type="primary", use_container_width=True):
        with st.spinner("Interrogating full-text manuscript and verifying page citations..."):
            try:
                synthesis = analyze_single_paper(active_paper)
                save_paper_analysis(selected_id, synthesis)
                active_analysis = synthesis
                st.success("Manuscript intelligence extracted and persisted.")
            except AIEngineError as err:
                st.error(str(err))
            except Exception as exc:
                st.error(f"Unexpected synthesis error: {exc}")


# ==================================================
# MANUSCRIPT METADATA HEADER CARD
# ==================================================

safe_title = html.escape(str(active_paper.get("title") or active_paper.get("name", "Untitled")))
safe_authors = html.escape(str(active_paper.get("authors", "Unspecified Authors")))
safe_filename = html.escape(str(active_paper.get("name", "")))
p_pages = int(active_paper.get("page_count", 0) or 0)
p_words = int(active_paper.get("word_count", 0) or 0)

status_pill = (
    status_badge(f"Synthesized · {active_analysis.get('analyzed_at', '')}", "emerald")
    if active_analysis
    else status_badge("Pending Synthesis", "gold")
)

render_html(f"""
<div style="
    background:#111716;
    border:1px solid #24332F;
    border-left:3px solid #10B981;
    border-radius:12px;
    padding:20px 24px;
    margin:14px 0 22px 0;">
    <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap;">
        <div>
            <div style="
                font-family:'Cormorant Garamond', Georgia, serif;
                color:#F4F1EA;
                font-size:26px;
                font-weight:600;
                line-height:1.22;">
                {safe_title}
            </div>
            <div style="color:#84A98C; font-size:13px; margin-top:5px;">
                {safe_authors}
            </div>
            <div style="
                font-family:'JetBrains Mono', monospace;
                color:#6E827B;
                font-size:11px;
                margin-top:8px;">
                SOURCE: {safe_filename} &nbsp;|&nbsp; {p_pages} PAGES &nbsp;|&nbsp; {p_words:,} WORDS
            </div>
        </div>
        <div>
            {status_pill}
        </div>
    </div>
</div>
""")

if not active_analysis:
    empty_state(
        title="Manuscript Ready for AI Interrogation",
        description=(
            "Click 'Run Deep Synthesis' above to extract research questions, methodology, "
            "empirical contributions, limitations, and page-referenced quotes."
        ),
        icon_name="intelligence",
    )
    st.stop()


# ==================================================
# 02. EXECUTIVE SYNTHESIS & RIGOR PROFILE
# ==================================================

section_header(
    "02",
    "Executive Synthesis & Rigor Profile",
    "High-level scholarly abstract and multi-dimensional quality assessment.",
)

exec_col, radar_col = st.columns([1.65, 1], gap="large")

with exec_col:
    safe_summary = html.escape(str(active_analysis.get("executive_summary", "")))
    domain_tags = active_analysis.get("domain_tags", [])
    tags_markup = "".join(
        f"""
        <span style="
            display:inline-block;
            background:#161F1D;
            border:1px solid #2F5247;
            color:#84A98C;
            font-family:'JetBrains Mono', monospace;
            font-size:10.5px;
            padding:4px 10px;
            border-radius:6px;
            margin:0 6px 6px 0;">
            {html.escape(str(tag))}
        </span>
        """
        for tag in domain_tags
    )

    render_html(f"""
    <div style="
        background:#111716;
        border:1px solid #24332F;
        border-radius:12px;
        padding:22px 24px;
        height:100%;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#C5A059;
            font-size:10.5px;
            letter-spacing:1.8px;
            font-weight:600;
            margin-bottom:10px;">
            EXECUTIVE ABSTRACT
        </div>
        <div style="
            color:#E6ECEA;
            font-size:14.5px;
            line-height:1.75;
            margin-bottom:18px;">
            {safe_summary}
        </div>
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#6E827B;
            font-size:10px;
            letter-spacing:1.4px;
            margin-bottom:8px;">
            DISCIPLINARY TAXONOMY
        </div>
        <div>{tags_markup}</div>
    </div>
    """)

with radar_col:
    rigor = active_analysis.get("rigor_scores", {})
    categories = [
        "Methodological Rigor",
        "Empirical Evidence",
        "Theoretical Depth",
        "Novelty",
        "Reproducibility",
    ]
    values = [
        int(rigor.get("methodological_rigor", 75)),
        int(rigor.get("empirical_evidence", 75)),
        int(rigor.get("theoretical_depth", 75)),
        int(rigor.get("novelty", 75)),
        int(rigor.get("reproducibility", 75)),
    ]

    fig_radar = go.Figure(
        data=[
            go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill="toself",
                fillcolor="rgba(16, 185, 129, 0.18)",
                line=dict(color="#10B981", width=2),
                marker=dict(color="#C5A059", size=6),
                hovertemplate="<b>%{theta}</b>: %{r}/100<extra></extra>",
            )
        ]
    )
    fig_radar.update_layout(
        height=280,
        margin=dict(l=42, r=42, t=24, b=24),
        paper_bgcolor="rgba(0,0,0,0)",
        polar=dict(
            bgcolor="#111716",
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                showticklabels=False,
                gridcolor="#24332F",
                linecolor="#24332F",
            ),
            angularaxis=dict(
                gridcolor="#24332F",
                linecolor="#24332F",
                tickfont=dict(color="#9FB0AA", size=10.5, family="Plus Jakarta Sans"),
            ),
        ),
        showlegend=False,
    )
    st.plotly_chart(fig_radar, use_container_width=True, config={"displayModeBar": False})


# ==================================================
# 03. STRUCTURED INTELLIGENCE DOSSIER (TABS)
# ==================================================

section_header(
    "03",
    "Structured Intelligence Dossier",
    "Detailed analytical breakdown grounded in the source publication.",
)

tab_rq, tab_findings, tab_limits, tab_concepts, tab_evidence = st.tabs(
    [
        "Research Questions & Methodology",
        "Findings & Contributions",
        "Limitations & Constraints",
        "Key Concepts",
        "Page-Referenced Evidence",
    ]
)

with tab_rq:
    rq_list = active_analysis.get("research_questions", [])
    meth = active_analysis.get("methodology", {})

    col_q, col_m = st.columns([1, 1.2], gap="large")
    with col_q:
        render_html("""
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#10B981;
            font-size:11px;
            letter-spacing:1.6px;
            margin-bottom:10px;">
            PRIMARY RESEARCH QUESTIONS
        </div>
        """)
        if rq_list:
            for idx, q in enumerate(rq_list, start=1):
                render_html(f"""
                <div style="
                    background:#111716;
                    border:1px solid #24332F;
                    border-radius:10px;
                    padding:14px 16px;
                    margin-bottom:10px;">
                    <span style="
                        font-family:'JetBrains Mono', monospace;
                        color:#C5A059;
                        font-size:11px;
                        font-weight:600;">
                        RQ 0{idx}
                    </span>
                    <div style="color:#F4F1EA; font-size:13.5px; line-height:1.6; margin-top:5px;">
                        {html.escape(str(q))}
                    </div>
                </div>
                """)
        else:
            st.info("No explicit research questions extracted.")

    with col_m:
        approach = html.escape(str(meth.get("approach", "Not specified")))
        design = html.escape(str(meth.get("design_details", "Not specified")))
        metrics = meth.get("evaluation_metrics", [])
        metrics_html = "".join(
            f"<li style='margin-bottom:5px; color:#E6ECEA;'>{html.escape(str(m))}</li>"
            for m in metrics
        ) or "<li style='color:#6E827B;'>No specific evaluation metrics listed</li>"

        render_html(f"""
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#10B981;
            font-size:11px;
            letter-spacing:1.6px;
            margin-bottom:10px;">
            METHODOLOGICAL ARCHITECTURE
        </div>
        <div style="
            background:#111716;
            border:1px solid #24332F;
            border-radius:12px;
            padding:18px 20px;">
            <div style="margin-bottom:14px;">
                <span style="
                    font-family:'JetBrains Mono', monospace;
                    color:#84A98C;
                    font-size:10px;
                    letter-spacing:1.2px;">
                    PARADIGM / APPROACH
                </span>
                <div style="color:#C5A059; font-weight:600; font-size:14.5px; margin-top:3px;">
                    {approach}
                </div>
            </div>
            <div style="margin-bottom:14px;">
                <span style="
                    font-family:'JetBrains Mono', monospace;
                    color:#84A98C;
                    font-size:10px;
                    letter-spacing:1.2px;">
                    EXPERIMENTAL / ANALYTICAL DESIGN
                </span>
                <div style="color:#E6ECEA; font-size:13.5px; line-height:1.65; margin-top:4px;">
                    {design}
                </div>
            </div>
            <div>
                <span style="
                    font-family:'JetBrains Mono', monospace;
                    color:#84A98C;
                    font-size:10px;
                    letter-spacing:1.2px;">
                    EVALUATION METRICS &amp; VALIDATION
                </span>
                <ul style="margin:6px 0 0 18px; font-size:13px; line-height:1.55;">
                    {metrics_html}
                </ul>
            </div>
        </div>
        """)

with tab_findings:
    f_col, c_col = st.columns(2, gap="large")
    with f_col:
        render_html("""
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#10B981;
            font-size:11px;
            letter-spacing:1.6px;
            margin-bottom:10px;">
            EMPIRICAL &amp; THEORETICAL FINDINGS
        </div>
        """)
        for idx, item in enumerate(active_analysis.get("key_findings", []), start=1):
            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-left:2px solid #10B981;
                border-radius:10px;
                padding:14px 16px;
                margin-bottom:10px;
                color:#E6ECEA;
                font-size:13.5px;
                line-height:1.6;">
                <span style="font-family:'JetBrains Mono', monospace; color:#10B981; font-size:11px; margin-right:8px;">
                    [F{idx:02d}]
                </span>
                {html.escape(str(item))}
            </div>
            """)

    with c_col:
        render_html("""
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#C5A059;
            font-size:11px;
            letter-spacing:1.6px;
            margin-bottom:10px;">
            SCHOLARLY CONTRIBUTIONS
        </div>
        """)
        for idx, item in enumerate(active_analysis.get("contributions", []), start=1):
            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-left:2px solid #C5A059;
                border-radius:10px;
                padding:14px 16px;
                margin-bottom:10px;
                color:#E6ECEA;
                font-size:13.5px;
                line-height:1.6;">
                <span style="font-family:'JetBrains Mono', monospace; color:#C5A059; font-size:11px; margin-right:8px;">
                    [C{idx:02d}]
                </span>
                {html.escape(str(item))}
            </div>
            """)

with tab_limits:
    limitations = active_analysis.get("limitations", [])
    if limitations:
        for idx, lim in enumerate(limitations, start=1):
            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-left:2px solid #84A98C;
                border-radius:10px;
                padding:15px 18px;
                margin-bottom:10px;
                color:#E6ECEA;
                font-size:13.5px;
                line-height:1.65;">
                <span style="
                    font-family:'JetBrains Mono', monospace;
                    color:#84A98C;
                    font-size:11px;
                    font-weight:600;
                    display:block;
                    margin-bottom:4px;">
                    LIMITATION 0{idx}
                </span>
                {html.escape(str(lim))}
            </div>
            """)
    else:
        st.info("No explicit limitations were extracted for this manuscript.")

with tab_concepts:
    concepts = active_analysis.get("key_concepts", [])
    if concepts:
        c_cols = st.columns(2, gap="medium")
        for idx, concept in enumerate(concepts):
            term = html.escape(str(concept.get("term", "Concept")))
            definition = html.escape(str(concept.get("definition", "")))
            with c_cols[idx % 2]:
                render_html(f"""
                <div style="
                    background:#111716;
                    border:1px solid #24332F;
                    border-radius:10px;
                    padding:16px 18px;
                    margin-bottom:12px;">
                    <div style="
                        font-family:'Cormorant Garamond', Georgia, serif;
                        color:#F4F1EA;
                        font-size:20px;
                        font-weight:600;
                        margin-bottom:6px;">
                        {term}
                    </div>
                    <div style="color:#9FB0AA; font-size:13px; line-height:1.6;">
                        {definition}
                    </div>
                </div>
                """)
    else:
        st.info("No key terminology extracted.")

with tab_evidence:
    evidence_items = active_analysis.get("page_evidence", [])
    if evidence_items:
        for ev in evidence_items:
            pg = html.escape(str(ev.get("page", "?")))
            claim = html.escape(str(ev.get("claim", "")))
            quote = html.escape(str(ev.get("quote", "")))

            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-radius:12px;
                padding:18px 20px;
                margin-bottom:12px;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                    <span style="
                        font-family:'JetBrains Mono', monospace;
                        background:rgba(16, 185, 129, 0.14);
                        color:#10B981;
                        border:1px solid #2F5247;
                        padding:3px 10px;
                        border-radius:6px;
                        font-size:11px;
                        font-weight:600;">
                        PAGE {pg} REFERENCE
                    </span>
                </div>
                <div style="color:#F4F1EA; font-size:14px; font-weight:600; margin-bottom:8px;">
                    {claim}
                </div>
                <div style="
                    background:#0D1312;
                    border-left:2px solid #C5A059;
                    padding:10px 14px;
                    border-radius:0 8px 8px 0;
                    color:#9FB0AA;
                    font-style:italic;
                    font-size:13px;
                    line-height:1.6;">
                    “{quote}”
                </div>
            </div>
            """)
    else:
        st.info("No page-referenced evidence excerpts were extracted.")

    st.download_button(
        label="Export Intelligence Dossier (JSON)",
        data=json.dumps(active_analysis, indent=2, ensure_ascii=False),
        file_name=f"{selected_id}_intelligence.json",
        mime="application/json",
    )


# ==================================================
# 04. INTERACTIVE PAGE-GROUNDED Q&A ASSISTANT
# ==================================================

section_header(
    "04",
    "Ask This Manuscript",
    "Interrogate the full text with custom questions and receive page-cited answers.",
)

qa_history_key = f"qa_history_{selected_id}"
if qa_history_key not in st.session_state:
    st.session_state[qa_history_key] = []

with st.form(f"qa_form_{selected_id}", clear_on_submit=True):
    q_col, q_btn_col = st.columns([3.2, 1], gap="medium")
    with q_col:
        user_q = st.text_input(
            "Ask a question about methodology, sample size, metrics, or results",
            placeholder="e.g., What sample size and statistical tests were used in the main experiment?",
            label_visibility="collapsed",
        )
    with q_btn_col:
        ask_submitted = st.form_submit_button("Ask Paper →", type="primary", use_container_width=True)

if ask_submitted and user_q.strip():
    with st.spinner("Searching page-indexed text and verifying citations..."):
        try:
            qa_result = ask_paper_question(active_paper, user_q)
            st.session_state[qa_history_key].insert(0, qa_result)
        except AIEngineError as err:
            st.error(str(err))
        except Exception as exc:
            st.error(f"Unexpected Q&A error: {exc}")

for item in st.session_state[qa_history_key]:
    q_safe = html.escape(str(item.get("question", "")))
    ans_safe = html.escape(str(item.get("direct_answer", "")))
    conf = str(item.get("confidence", "High"))
    conf_badge = status_badge(f"Confidence: {conf}", "emerald" if conf == "High" else "gold")
    cites = item.get("supporting_citations", [])
    cites_html = "".join(
        f"""
        <div style="
            background:#0D1312;
            border-left:2px solid #10B981;
            padding:8px 12px;
            margin-top:8px;
            border-radius:0 8px 8px 0;
            color:#9FB0AA;
            font-size:12.5px;">
            <strong style="color:#10B981; font-family:'JetBrains Mono', monospace;">[Page {html.escape(str(c.get('page', '?')))}]</strong>
            “{html.escape(str(c.get('quote', '')))}”
        </div>
        """
        for c in cites
    )

    render_html(f"""
    <div style="
        background:#111716;
        border:1px solid #24332F;
        border-radius:12px;
        padding:18px 20px;
        margin-top:12px;">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:8px; flex-wrap:wrap;">
            <div style="color:#F8FAFC; font-weight:700; font-size:14.5px;">Q: {q_safe}</div>
            <div>{conf_badge}</div>
        </div>
        <div style="color:#E6ECEA; font-size:14px; line-height:1.68;">
            {ans_safe}
        </div>
        {cites_html}
    </div>
    """)