"""
ResearchLens AI — Module 03: Comparative Analysis.
Cross-paper methodological synthesis, multi-dimensional rigor visualization,
and structured consensus/divergence matrices.
"""

import html
import json
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

from ui.theme import apply_theme
from ui.assets import PAGE_FAVICON_SVG
from ui.components import (
    render_sidebar,
    page_header,
    section_header,
    status_badge,
    empty_state,
    render_html,
)
from services.storage import init_workspace_state, save_comparative_report
from services.ai_engine import compare_papers, AIEngineError


# ==================================================
# HELPER: PROVENANCE BADGES & EVIDENCE PILLS
# ==================================================

def _theory_provenance_badge(provenance: str) -> str:
    """Visually distinguishes explicitly stated theories from inferred or unstated framing."""
    prov = str(provenance or "").strip()
    lower = prov.lower()
    if "explicitly stated" in lower and "not" not in lower:
        return status_badge("Explicitly Stated", "emerald")
    if "inferred" in lower:
        return status_badge("Inferred Conceptual Framing", "gold")
    if "not explicitly stated" in lower or not prov:
        return status_badge("Not Explicitly Stated", "muted")
    return status_badge(prov, "blue")


def _render_evidence_pills(refs: list, paper_title: str = "") -> str:
    """Renders verified page reference pills or an explicit unverified notice without fabricating citations."""
    valid_refs = [str(r).strip() for r in (refs or []) if str(r).strip()] if isinstance(refs, list) else []
    prefix = f"{html.escape(paper_title)} · " if paper_title else ""
    if not valid_refs:
        return """
        <div style="margin-top:10px; color:#6E827B; font-family:'JetBrains Mono', monospace; font-size:10.5px;">
            SOURCE PAGE REFERENCES: Not available in the indexed source material
        </div>
        """
    pills = "".join(
        f"""
        <span style="
            display:inline-block;
            background:#161F1D;
            border:1px solid #2F5247;
            color:#10B981;
            font-family:'JetBrains Mono', monospace;
            font-size:10px;
            padding:3px 8px;
            border-radius:5px;
            margin:4px 5px 0 0;">
            {prefix}{html.escape(ref)}
        </span>
        """
        for ref in valid_refs
    )
    return f"""
    <div style="margin-top:10px;">
        <span style="
            font-family:'JetBrains Mono', monospace;
            color:#84A98C;
            font-size:9.5px;
            letter-spacing:1.1px;
            display:block;
            margin-bottom:2px;">
            VERIFIED EVIDENCE REFERENCES
        </span>
        {pills}
    </div>
    """


def _is_enriched_comparative_report(report: dict | None) -> bool:
    """Checks whether a comparative report contains the upgraded Phase 1 educational/methodological fields."""
    if not isinstance(report, dict) or not report:
        return False
    if report.get("methodological_assessments") or report.get("theoretical_framework_assessments"):
        return True
    slg = report.get("student_learning_guide")
    if isinstance(slg, dict) and any(str(v or "").strip() for v in slg.values()):
        return True
    ri = report.get("research_implications")
    if isinstance(ri, dict) and (ri.get("combined_contribution") or ri.get("unresolved_questions") or ri.get("future_research_directions")):
        return True
    return False


# ==================================================
# PAGE CONFIGURATION & THEME
# ==================================================

st.set_page_config(
    page_title="Comparative Analysis | ResearchLens AI",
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
    eyebrow="MODULE 03 // CROSS-STUDY SYNTHESIS",
    title="Comparative Analysis",
    description=(
        "Contrast methodological architectures, empirical outcomes, and theoretical frameworks "
        "across multiple scholarly publications simultaneously."
    ),
    banner_variant="compare",
)

papers = st.session_state.get("research_papers", [])
analyses = st.session_state.get("paper_analyses", {})
reports = st.session_state.get("comparative_reports", [])

if len(papers) < 2:
    empty_state(
        title="At Least Two Manuscripts Required",
        description=(
            "Comparative synthesis requires two or more publications in your Research Library. "
            "Upload additional PDFs to unlock cross-study benchmarking."
        ),
        icon_name="compare",
    )
    if st.button("Open Research Library", type="primary"):
        st.switch_page("pages/1_Research_Library.py")
    st.stop()


# ==================================================
# 01. COHORT SELECTION & SYNTHESIS TRIGGER
# ==================================================

section_header(
    "01",
    "Select Comparison Cohort",
    "Choose two or more publications from your library to synthesize a cross-study benchmark.",
)

paper_map = {p["id"]: p for p in papers}
all_ids = list(paper_map.keys())
default_selection = all_ids[: min(3, len(all_ids))]

sel_col, btn_col = st.columns([2.8, 1.2], gap="medium")

with sel_col:
    selected_ids = st.multiselect(
        "Publications to Compare",
        options=all_ids,
        default=default_selection,
        format_func=lambda pid: (
            f"{paper_map[pid].get('title') or paper_map[pid].get('name')} "
            f"({'Synthesized' if pid in analyses else 'Full-Text'})"
        ),
        label_visibility="collapsed",
    )

with btn_col:
    run_compare = st.button(
        "Synthesize Comparison",
        type="primary",
        use_container_width=True,
        disabled=len(selected_ids) < 2,
    )

if len(selected_ids) < 2:
    st.warning("Select at least 2 publications above to run a comparative analysis.")

if run_compare and len(selected_ids) >= 2:
    chosen_papers = [paper_map[pid] for pid in selected_ids]
    with st.spinner("Cross-examining methodologies, empirical findings, and theoretical frameworks..."):
        try:
            new_report = compare_papers(chosen_papers, analyses)
            save_comparative_report(new_report)
            reports = st.session_state.get("comparative_reports", [])
            st.session_state["compare_notice"] = "Comparative synthesis completed and archived."
            st.rerun()
        except AIEngineError as err:
            st.error(str(err))
        except Exception as exc:
            st.error(f"Unexpected comparative synthesis error: {exc}")

if "compare_notice" in st.session_state:
    st.success(st.session_state.pop("compare_notice"))


# ==================================================
# ACTIVE REPORT VIEWER
# ==================================================

if not reports:
    empty_state(
        title="No Comparative Synthesis Generated Yet",
        description=(
            "Select two or more manuscripts above and click 'Synthesize Comparison' to generate "
            "a structured methodological matrix and dimensional benchmark."
        ),
        icon_name="compare",
    )
    st.stop()

active_report = reports[0]
if len(reports) > 1:
    report_idx = st.selectbox(
        "Archived Comparative Reports",
        options=list(range(len(reports))),
        format_func=lambda i: (
            f"Synthesis ({reports[i].get('generated_at', 'Recent')}) — "
            + " vs. ".join(t[:32] for t in reports[i].get("paper_titles", []))
        ),
    )
    active_report = reports[report_idx]

# Epistemic Transparency Banner (shown when present, with legacy fallback notice)
disclaimer_raw = str(active_report.get("interpretation_disclaimer") or "").strip()
if disclaimer_raw:
    render_html(f"""
    <div style="
        background:rgba(16, 185, 129, 0.06);
        border:1px solid #24332F;
        border-left:3px solid #C5A059;
        border-radius:10px;
        padding:12px 16px;
        margin:14px 0 8px 0;
        display:flex;
        align-items:flex-start;
        gap:12px;">
        <span style="
            font-family:'JetBrains Mono', monospace;
            color:#C5A059;
            font-size:10.5px;
            font-weight:700;
            letter-spacing:1.2px;
            white-space:nowrap;
            margin-top:2px;">
            EPISTEMIC NOTE
        </span>
        <span style="color:#94A3B8; font-size:13px; line-height:1.55;">
            {html.escape(disclaimer_raw)}
        </span>
    </div>
    """)
elif not _is_enriched_comparative_report(active_report):
    st.info(
        "Viewing an archived comparative report. Click 'Synthesize Comparison' above to generate "
        "per-paper methodological assessments, theoretical provenance, and a student learning guide."
    )


# ==================================================
# 02. EXECUTIVE COMPARATIVE SYNTHESIS & BENCHMARK CHART
# ==================================================

section_header(
    "02",
    "Cross-Study Trajectory & Dimensional Benchmark",
    "Macro-level synthesis and multi-axis scholarly comparison across selected studies.",
)

overview_col, chart_col = st.columns([1.45, 1.15], gap="large")

with overview_col:
    safe_overview = html.escape(str(active_report.get("synthesis_overview", "")))
    compared_titles = active_report.get("paper_titles", [])
    pills_html = "".join(
        f"""
        <div style="
            background:#161F1D;
            border:1px solid #2F5247;
            border-radius:8px;
            padding:8px 12px;
            margin-bottom:7px;
            color:#F4F1EA;
            font-size:12.5px;">
            <span style="font-family:'JetBrains Mono', monospace; color:#10B981; margin-right:8px;">
                0{idx}
            </span>
            {html.escape(str(t))}
        </div>
        """
        for idx, t in enumerate(compared_titles, start=1)
    )

    render_html(f"""
    <div style="
        background:#111716;
        border:1px solid #24332F;
        border-radius:12px;
        padding:22px 24px;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#C5A059;
            font-size:10.5px;
            letter-spacing:1.8px;
            font-weight:600;
            margin-bottom:10px;">
            SYNTHESIS OVERVIEW
        </div>
        <div style="
            color:#E6ECEA;
            font-size:14.5px;
            line-height:1.75;
            margin-bottom:18px;">
            {safe_overview}
        </div>
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#84A98C;
            font-size:10px;
            letter-spacing:1.4px;
            margin-bottom:8px;">
            EVALUATED COHORT
        </div>
        {pills_html}
    </div>
    """)

with chart_col:
    dim_scores = active_report.get("dimension_scores", [])
    if dim_scores:
        palette = ["#10B981", "#C5A059", "#84A98C", "#38BDF8", "#F4F1EA"]
        categories = [
            "Methodological Rigor",
            "Empirical Depth",
            "Theoretical Novelty",
            "Generalizability",
            "Reproducibility",
        ]

        fig_comp = go.Figure()
        for idx, entry in enumerate(dim_scores):
            color = palette[idx % len(palette)]
            short_name = str(entry.get("paper_title", f"Study {idx + 1}"))
            if len(short_name) > 28:
                short_name = short_name[:28] + "..."

            vals = [
                int(entry.get("methodological_rigor", 75)),
                int(entry.get("empirical_depth", 75)),
                int(entry.get("theoretical_novelty", 75)),
                int(entry.get("generalizability", 75)),
                int(entry.get("clarity_reproducibility", 75)),
            ]

            fig_comp.add_trace(
                go.Scatterpolar(
                    r=vals + [vals[0]],
                    theta=categories + [categories[0]],
                    name=short_name,
                    line=dict(color=color, width=2),
                    marker=dict(size=5),
                    fill="toself",
                    opacity=0.72,
                )
            )

        fig_comp.update_layout(
            height=330,
            margin=dict(l=38, r=38, t=28, b=42),
            paper_bgcolor="rgba(0,0,0,0)",
            polar=dict(
                bgcolor="#111716",
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    showticklabels=False,
                    gridcolor="#24332F",
                ),
                angularaxis=dict(
                    gridcolor="#24332F",
                    tickfont=dict(color="#9FB0AA", size=10.5, family="Plus Jakarta Sans"),
                ),
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.22,
                xanchor="center",
                x=0.5,
                font=dict(color="#E6ECEA", size=11),
            ),
        )
        st.plotly_chart(fig_comp, use_container_width=True, config={"displayModeBar": False})


# ==================================================
# 03. STRUCTURED COMPARISON MATRIX
# ==================================================

section_header(
    "03",
    "Structured Comparison Matrix",
    "Side-by-side breakdown of research focus, design paradigm, outcomes, and constraints.",
)

matrix_rows = active_report.get("comparison_matrix", [])
if matrix_rows:
    df_matrix = pd.DataFrame(matrix_rows)
    rename_map = {
        "paper_title": "Publication",
        "primary_focus": "Primary Research Focus",
        "methodology_type": "Methodology & Design",
        "key_outcome": "Primary Empirical Outcome",
        "major_limitation": "Key Limitation",
    }
    df_display = df_matrix.rename(columns={k: v for k, v in rename_map.items() if k in df_matrix.columns})

    # Render a sleek obsidian HTML comparison matrix instead of Streamlit's light-themed dataframe
    headers_html = "".join(
        f"<th style='text-align:left; padding:13px 16px; color:#10B981; font-family:\"JetBrains Mono\",monospace; font-size:11px; letter-spacing:1.2px; border-bottom:1px solid #242E2B; background:#0F1413;'>{html.escape(str(col)).upper()}</th>"
        for col in df_display.columns
    )
    body_rows_html = ""
    for _, row in df_display.iterrows():
        cells = "".join(
            f"<td style='padding:14px 16px; color:#E2E8F0; font-size:13.5px; line-height:1.55; border-bottom:1px solid #1A2220; vertical-align:top;'>{html.escape(str(val))}</td>"
            for val in row.values
        )
        body_rows_html += f"<tr style='background:#0B0F0E;'>{cells}</tr>"

    render_html(f"""
    <div style="overflow-x:auto; border:1px solid #1E2624; border-radius:14px; margin-bottom:16px;">
        <table style="width:100%; border-collapse:collapse; font-family:'Plus Jakarta Sans', sans-serif;">
            <thead><tr>{headers_html}</tr></thead>
            <tbody>{body_rows_html}</tbody>
        </table>
    </div>
    """)

    exp_col1, exp_col2 = st.columns([1, 1])
    with exp_col1:
        st.download_button(
            label="Export Matrix as CSV",
            data=df_display.to_csv(index=False).encode("utf-8"),
            file_name="researchlens_comparative_matrix.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with exp_col2:
        st.download_button(
            label="Export Full Synthesis (JSON)",
            data=json.dumps(active_report, indent=2, ensure_ascii=False),
            file_name="researchlens_comparative_report.json",
            mime="application/json",
            use_container_width=True,
        )


# ==================================================
# 04. CONVERGENCE, DIVERGENCE & THEORETICAL FRAMEWORKS
# ==================================================

section_header(
    "04",
    "Convergence, Divergence & Theoretical Synthesis",
    "Detailed examination of scholarly consensus, methodological tension, and conceptual framing.",
)

sim_col, diff_col = st.columns(2, gap="large")

with sim_col:
    render_html("""
    <div style="
        font-family:'JetBrains Mono', monospace;
        color:#10B981;
        font-size:11px;
        letter-spacing:1.6px;
        margin-bottom:10px;">
        EMPIRICAL &amp; CONCEPTUAL SIMILARITIES
    </div>
    """)
    for idx, sim in enumerate(active_report.get("key_similarities", []), start=1):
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
                [S{idx:02d}]
            </span>
            {html.escape(str(sim))}
        </div>
        """)

with diff_col:
    render_html("""
    <div style="
        font-family:'JetBrains Mono', monospace;
        color:#C5A059;
        font-size:11px;
        letter-spacing:1.6px;
        margin-bottom:10px;">
        METHODOLOGICAL &amp; OUTCOME DIVERGENCES
    </div>
    """)
    for idx, diff in enumerate(active_report.get("key_differences", []), start=1):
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
                [D{idx:02d}]
            </span>
            {html.escape(str(diff))}
        </div>
        """)

m_col, t_col = st.columns(2, gap="large")
with m_col:
    render_html(f"""
    <div style="
        background:#111716;
        border:1px solid #24332F;
        border-radius:12px;
        padding:20px 22px;
        margin-top:8px;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#84A98C;
            font-size:10.5px;
            letter-spacing:1.6px;
            margin-bottom:8px;">
            METHODOLOGICAL SYNTHESIS
        </div>
        <div style="color:#E6ECEA; font-size:13.5px; line-height:1.7;">
            {html.escape(str(active_report.get("methodological_comparison", "")))}
        </div>
    </div>
    """)

with t_col:
    render_html(f"""
    <div style="
        background:#111716;
        border:1px solid #24332F;
        border-radius:12px;
        padding:20px 22px;
        margin-top:8px;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#84A98C;
            font-size:10.5px;
            letter-spacing:1.6px;
            margin-bottom:8px;">
            THEORETICAL FRAMEWORKS
        </div>
        <div style="color:#E6ECEA; font-size:13.5px; line-height:1.7;">
            {html.escape(str(active_report.get("theoretical_frameworks", "")))}
        </div>
    </div>
    """)


# ==================================================
# 05. PER-PAPER METHODOLOGICAL ASSESSMENTS
# ==================================================

meth_assessments = active_report.get("methodological_assessments")
if isinstance(meth_assessments, list) and meth_assessments:
    section_header(
        "05",
        "Methodological Assessments by Study",
        "Structured examination of each paper's research design, data collection, analytical techniques, strengths, limitations, and fit for its objectives.",
    )

    for idx, ma in enumerate(meth_assessments, start=1):
        if not isinstance(ma, dict):
            continue
        p_title = str(ma.get("paper_title") or f"Study {idx}")
        r_design = html.escape(str(ma.get("research_design") or "Not clearly reported in the supplied manuscript"))
        r_approach = html.escape(str(ma.get("research_approach") or "Not clearly reported in the supplied manuscript"))
        d_collect = html.escape(str(ma.get("data_collection_method") or "Not clearly reported in the supplied manuscript"))
        s_context = html.escape(str(ma.get("sample_and_context") or "Not clearly reported in the supplied manuscript"))
        a_tech = html.escape(str(ma.get("analytical_techniques") or "Not clearly reported in the supplied manuscript"))
        m_strength = html.escape(str(ma.get("methodological_strengths") or ""))
        m_limit = html.escape(str(ma.get("methodological_limitations") or ""))
        m_suit = html.escape(str(ma.get("suitability_for_objectives") or ""))
        ev_pills = _render_evidence_pills(ma.get("evidence_references", []), p_title)

        strength_html = (
            f"<div style='margin-bottom:8px;'><strong style='color:#10B981; font-family:\"JetBrains Mono\",monospace; font-size:10.5px;'>STRENGTHS (WHAT IT ESTABLISHES):</strong> <span style='color:#E6ECEA;'>{m_strength}</span></div>"
            if m_strength
            else ""
        )
        limit_html = (
            f"<div style='margin-bottom:8px;'><strong style='color:#C5A059; font-family:\"JetBrains Mono\",monospace; font-size:10.5px;'>LIMITATIONS (WHAT IT CANNOT ESTABLISH):</strong> <span style='color:#CBD5E1;'>{m_limit}</span></div>"
            if m_limit
            else ""
        )
        suit_html = (
            f"<div><strong style='color:#38BDF8; font-family:\"JetBrains Mono\",monospace; font-size:10.5px;'>SUITABILITY FOR RESEARCH OBJECTIVES:</strong> <span style='color:#E6ECEA;'>{m_suit}</span></div>"
            if m_suit
            else ""
        )

        render_html(f"""
        <div style="
            background:#111716;
            border:1px solid #24332F;
            border-left:3px solid #10B981;
            border-radius:12px;
            padding:20px 22px;
            margin-bottom:14px;">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:12px; flex-wrap:wrap;">
                <div style="
                    font-family:'Cormorant Garamond', Georgia, serif;
                    color:#F4F1EA;
                    font-size:21px;
                    font-weight:600;">
                    <span style="font-family:'JetBrains Mono', monospace; color:#10B981; font-size:12px; margin-right:8px;">0{idx}</span>
                    {html.escape(p_title)}
                </div>
                <div>{status_badge(r_approach, "blue")}</div>
            </div>
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(230px, 1fr)); gap:12px; margin-bottom:14px;">
                <div style="background:#0D1312; border:1px solid #1E2624; border-radius:8px; padding:10px 12px;">
                    <div style="font-family:'JetBrains Mono', monospace; color:#84A98C; font-size:9.5px; letter-spacing:1.1px; margin-bottom:4px;">RESEARCH DESIGN</div>
                    <div style="color:#E6ECEA; font-size:13px; line-height:1.5;">{r_design}</div>
                </div>
                <div style="background:#0D1312; border:1px solid #1E2624; border-radius:8px; padding:10px 12px;">
                    <div style="font-family:'JetBrains Mono', monospace; color:#84A98C; font-size:9.5px; letter-spacing:1.1px; margin-bottom:4px;">DATA COLLECTION METHOD</div>
                    <div style="color:#E6ECEA; font-size:13px; line-height:1.5;">{d_collect}</div>
                </div>
                <div style="background:#0D1312; border:1px solid #1E2624; border-radius:8px; padding:10px 12px;">
                    <div style="font-family:'JetBrains Mono', monospace; color:#84A98C; font-size:9.5px; letter-spacing:1.1px; margin-bottom:4px;">SAMPLE &amp; CONTEXT</div>
                    <div style="color:#E6ECEA; font-size:13px; line-height:1.5;">{s_context}</div>
                </div>
                <div style="background:#0D1312; border:1px solid #1E2624; border-radius:8px; padding:10px 12px;">
                    <div style="font-family:'JetBrains Mono', monospace; color:#84A98C; font-size:9.5px; letter-spacing:1.1px; margin-bottom:4px;">ANALYTICAL TECHNIQUES</div>
                    <div style="color:#E6ECEA; font-size:13px; line-height:1.5;">{a_tech}</div>
                </div>
            </div>
            <div style="font-size:13.2px; line-height:1.62;">
                {strength_html}
                {limit_html}
                {suit_html}
            </div>
            {ev_pills}
        </div>
        """)


# ==================================================
# 06. THEORETICAL FRAMEWORK ASSESSMENTS
# ==================================================

theo_assessments = active_report.get("theoretical_framework_assessments")
if isinstance(theo_assessments, list) and theo_assessments:
    section_header(
        "06",
        "Theoretical Framework Assessments",
        "Evaluation of explicitly stated theories versus inferred conceptual framing across each study.",
    )

    t_cols = st.columns(2, gap="medium")
    for idx, ta in enumerate(theo_assessments):
        if not isinstance(ta, dict):
            continue
        p_title = str(ta.get("paper_title") or f"Study {idx + 1}")
        prov_str = str(ta.get("framework_provenance") or "Not Explicitly Stated")
        prov_badge = _theory_provenance_badge(prov_str)

        frameworks_list = ta.get("stated_frameworks") if isinstance(ta.get("stated_frameworks"), list) else []
        frameworks_clean = [str(f).strip() for f in frameworks_list if str(f).strip()]
        frameworks_text = html.escape(", ".join(frameworks_clean)) if frameworks_clean else "None explicitly stated"

        how_applied = html.escape(str(ta.get("how_theory_is_applied") or "").strip())
        role_rel = html.escape(str(ta.get("role_in_relationships") or "").strip())
        theo_contrib = html.escape(str(ta.get("theoretical_contributions") or "").strip())
        ev_pills = _render_evidence_pills(ta.get("evidence_references", []), p_title)

        inferred_caution = ""
        if "inferred" in prov_str.lower():
            inferred_caution = """
            <div style="
                background:rgba(197, 160, 89, 0.08);
                border:1px solid rgba(197, 160, 89, 0.28);
                border-radius:6px;
                padding:6px 10px;
                color:#C5A059;
                font-size:11.5px;
                margin-bottom:10px;">
                Note: Conceptual framing inferred from study design; not explicitly named as a formal theory by the authors.
            </div>
            """

        rows_html = ""
        if how_applied and how_applied != "Not clearly reported in the supplied manuscript":
            rows_html += f"<div style='margin-bottom:7px;'><strong style='color:#84A98C; font-family:\"JetBrains Mono\",monospace; font-size:10px;'>APPLICATION:</strong> <span style='color:#E6ECEA;'>{how_applied}</span></div>"
        if role_rel and role_rel != "Not clearly reported in the supplied manuscript":
            rows_html += f"<div style='margin-bottom:7px;'><strong style='color:#84A98C; font-family:\"JetBrains Mono\",monospace; font-size:10px;'>ROLE IN RELATIONSHIPS:</strong> <span style='color:#CBD5E1;'>{role_rel}</span></div>"
        if theo_contrib:
            rows_html += f"<div><strong style='color:#10B981; font-family:\"JetBrains Mono\",monospace; font-size:10px;'>THEORETICAL CONTRIBUTION:</strong> <span style='color:#E6ECEA;'>{theo_contrib}</span></div>"

        with t_cols[idx % 2]:
            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-top:2px solid #C5A059;
                border-radius:12px;
                padding:18px 20px;
                margin-bottom:14px;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:8px; flex-wrap:wrap;">
                    <div style="
                        font-family:'Cormorant Garamond', Georgia, serif;
                        color:#F4F1EA;
                        font-size:20px;
                        font-weight:600;
                        line-height:1.25;">
                        {html.escape(p_title)}
                    </div>
                    <div>{prov_badge}</div>
                </div>
                {inferred_caution}
                <div style="
                    background:#0D1312;
                    border-left:2px solid #C5A059;
                    padding:8px 12px;
                    border-radius:0 8px 8px 0;
                    margin-bottom:10px;">
                    <span style="font-family:'JetBrains Mono', monospace; color:#C5A059; font-size:9.5px; letter-spacing:1.1px; display:block; margin-bottom:2px;">
                        IDENTIFIED FRAMEWORKS
                    </span>
                    <span style="color:#F8FAFC; font-size:13.5px; font-weight:600;">{frameworks_text}</span>
                </div>
                <div style="font-size:13px; line-height:1.6;">
                    {rows_html}
                </div>
                {ev_pills}
            </div>
            """)


# ==================================================
# 07. WHAT STUDENTS CAN LEARN FROM THESE STUDIES
# ==================================================

slg = active_report.get("student_learning_guide")
if isinstance(slg, dict) and any(str(v or "").strip() for v in slg.values()):
    section_header(
        "07",
        "What Students Can Learn From These Studies",
        "Plain-language comparative synthesis highlighting key takeaways, methodological choices, and open boundaries.",
    )

    guide_items = [
        ("WHAT BOTH STUDIES TEACH", slg.get("what_both_studies_teach"), "#10B981"),
        ("KEY SIMILARITIES EXPLAINED", slg.get("key_similarities_explained"), "#38BDF8"),
        ("KEY DIFFERENCES EXPLAINED", slg.get("key_differences_explained"), "#C5A059"),
        ("UNDERSTANDING METHODOLOGICAL CHOICES", slg.get("understanding_methodological_choices"), "#84A98C"),
        ("WHAT REMAINS UNCERTAIN", slg.get("what_remains_uncertain"), "#FB7185"),
        ("LESSONS FOR FUTURE RESEARCH", slg.get("lessons_for_future_research"), "#10B981"),
    ]
    populated_guide = [(lbl, str(val).strip(), acc) for lbl, val, acc in guide_items if str(val or "").strip()]

    g_cols = st.columns(2, gap="medium")
    for idx, (label, text_val, accent_hex) in enumerate(populated_guide):
        with g_cols[idx % 2]:
            render_html(f"""
            <div class="lv-card" style="
                padding:18px 20px;
                margin-bottom:12px;
                border-left:3px solid {accent_hex};">
                <div style="
                    font-family:'JetBrains Mono', monospace;
                    color:{accent_hex};
                    font-size:10.5px;
                    letter-spacing:1.4px;
                    font-weight:700;
                    margin-bottom:8px;">
                    {html.escape(label)}
                </div>
                <div style="color:#E6ECEA; font-size:13.8px; line-height:1.65;">
                    {html.escape(text_val)}
                </div>
            </div>
            """)


# ==================================================
# 08. RESEARCH IMPLICATIONS & FUTURE DIRECTIONS
# ==================================================

ri = active_report.get("research_implications")
if isinstance(ri, dict):
    combined_c = str(ri.get("combined_contribution") or "").strip()
    unresolved_q = [str(q).strip() for q in (ri.get("unresolved_questions") or []) if str(q).strip()] if isinstance(ri.get("unresolved_questions"), list) else []
    future_dir = [str(d).strip() for d in (ri.get("future_research_directions") or []) if str(d).strip()] if isinstance(ri.get("future_research_directions"), list) else []

    if combined_c or unresolved_q or future_dir:
        section_header(
            "08",
            "Research Implications & Future Directions",
            "Collective scholarly contribution, unresolved empirical questions, and next-step directions grounded in this cohort.",
        )

        if combined_c:
            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-left:3px solid #10B981;
                border-radius:12px;
                padding:18px 22px;
                margin-bottom:14px;">
                <div style="
                    font-family:'JetBrains Mono', monospace;
                    color:#10B981;
                    font-size:10.5px;
                    letter-spacing:1.6px;
                    font-weight:700;
                    margin-bottom:8px;">
                    COMBINED CONTRIBUTION
                </div>
                <div style="color:#F8FAFC; font-size:14.2px; line-height:1.7;">
                    {html.escape(combined_c)}
                </div>
            </div>
            """)

        imp_c1, imp_c2 = st.columns(2, gap="large")
        with imp_c1:
            if unresolved_q:
                render_html("""
                <div style="
                    font-family:'JetBrains Mono', monospace;
                    color:#C5A059;
                    font-size:11px;
                    letter-spacing:1.6px;
                    margin-bottom:10px;">
                    UNRESOLVED QUESTIONS
                </div>
                """)
                for idx, uq in enumerate(unresolved_q, start=1):
                    render_html(f"""
                    <div style="
                        background:#111716;
                        border:1px solid #24332F;
                        border-left:2px solid #C5A059;
                        border-radius:10px;
                        padding:13px 16px;
                        margin-bottom:10px;
                        color:#E6ECEA;
                        font-size:13.5px;
                        line-height:1.6;">
                        <span style="font-family:'JetBrains Mono', monospace; color:#C5A059; font-size:11px; margin-right:8px;">
                            [UQ{idx:02d}]
                        </span>
                        {html.escape(uq)}
                    </div>
                    """)

        with imp_c2:
            if future_dir:
                render_html("""
                <div style="
                    font-family:'JetBrains Mono', monospace;
                    color:#10B981;
                    font-size:11px;
                    letter-spacing:1.6px;
                    margin-bottom:10px;">
                    FUTURE RESEARCH DIRECTIONS
                </div>
                """)
                for idx, fd in enumerate(future_dir, start=1):
                    render_html(f"""
                    <div style="
                        background:#111716;
                        border:1px solid #24332F;
                        border-left:2px solid #10B981;
                        border-radius:10px;
                        padding:13px 16px;
                        margin-bottom:10px;
                        color:#E6ECEA;
                        font-size:13.5px;
                        line-height:1.6;">
                        <span style="font-family:'JetBrains Mono', monospace; color:#10B981; font-size:11px; margin-right:8px;">
                            [FD{idx:02d}]
                        </span>
                        {html.escape(fd)}
                    </div>
                    """)