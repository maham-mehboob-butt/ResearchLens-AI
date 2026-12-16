"""
ResearchLens AI — Module 04: Research Gap Explorer.
Cross-corpus frontier discovery, systemic limitation detection, validated empirical contradiction
analysis, student-oriented research proposals, and interactive Plotly topic network visualization.
"""

import html
import json
import math
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

from ui.theme import apply_theme
from ui.assets import PAGE_FAVICON_SVG
from ui.components import (
    render_sidebar,
    page_header,
    section_header,
    metric_card,
    status_badge,
    empty_state,
    render_html,
)
from services.storage import init_workspace_state, save_research_gaps
from services.ai_engine import explore_research_gaps, AIEngineError


# ==================================================
# PAGE CONFIGURATION & THEME
# ==================================================

st.set_page_config(
    page_title="Research Gap Explorer | ResearchLens AI",
    page_icon=PAGE_FAVICON_SVG,
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_theme()
init_workspace_state()
render_sidebar()


# ==================================================
# HELPER: PROVENANCE, COMPARABILITY & SCOPE BADGES
# ==================================================

def _provenance_badge(evidence_basis: str) -> str:
    """Returns a distinct visual badge distinguishing author-reported vs. inferred claims."""
    basis = str(evidence_basis or "").strip()
    lower = basis.lower()
    if "author-reported" in lower:
        return status_badge("Author-Reported Limitation", "emerald")
    if "cross-study" in lower:
        return status_badge("Cross-Study Inference", "blue")
    if basis:
        return status_badge(basis, "muted")
    return ""


def _comparability_badge(comparability_check: str) -> tuple[str, str]:
    """
    Returns (badge_html, border_color) distinguishing true empirical contradictions
    from construct/context differences or insufficient evidence.
    """
    check = str(comparability_check or "").strip()
    lower = check.lower()
    if "genuine" in lower or "conflicting empirical" in lower:
        return status_badge(check, "rose"), "#FB7185"
    if "context-dependent" in lower:
        return status_badge(check, "gold"), "#C5A059"
    if "different constructs" in lower or "outcome measures" in lower:
        return status_badge(check, "blue"), "#38BDF8"
    if check:
        return status_badge(check, "muted"), "#64748B"
    return "", "#C5A059"


def _student_scope_badge(student_scope: str) -> str:
    """Returns a clear academic level badge for student research proposals."""
    scope = str(student_scope or "").strip()
    lower = scope.lower()
    if "course" in lower:
        return status_badge(scope, "emerald")
    if "undergraduate" in lower:
        return status_badge(scope, "blue")
    if "master" in lower:
        return status_badge(scope, "gold")
    if "doctoral" in lower or "advanced" in lower:
        return status_badge(scope, "rose")
    if scope:
        return status_badge(scope, "muted")
    return ""


def _render_source_pills(source_papers: list) -> str:
    """Renders verified source paper & page reference pills without inventing citations."""
    if not isinstance(source_papers, list):
        return ""
    valid_sources = [str(s).strip() for s in source_papers if str(s).strip()]
    if not valid_sources:
        return ""
    pills = "".join(
        f"""
        <span style="
            display:inline-block;
            background:#161F1D;
            border:1px solid #2F5247;
            color:#84A98C;
            font-family:'JetBrains Mono', monospace;
            font-size:10px;
            padding:3px 8px;
            border-radius:5px;
            margin:4px 5px 0 0;">
            {html.escape(src)}
        </span>
        """
        for src in valid_sources
    )
    return f"""
    <div style="margin-top:8px;">
        <span style="
            font-family:'JetBrains Mono', monospace;
            color:#6E827B;
            font-size:9.5px;
            letter-spacing:1.1px;
            display:block;
            margin-bottom:2px;">
            SOURCE PAPERS &amp; PAGE REFERENCES
        </span>
        {pills}
    </div>
    """


# ==================================================
# HELPER: INTERACTIVE TOPIC TOPOLOGY GRAPH
# ==================================================

def _build_topic_network_figure(network_data: dict) -> go.Figure | None:
    """
    Constructs a dark-emerald editorial Plotly network visualization
    mapping Core Themes, Methodologies, and Research Gaps.
    """
    nodes = network_data.get("nodes", [])
    edges = network_data.get("edges", [])
    if not nodes:
        return None

    node_ids = [str(n.get("id", f"Node {i}")) for i, n in enumerate(nodes)]
    node_count = len(node_ids)

    positions: dict[str, tuple[float, float]] = {}
    for idx, node in enumerate(nodes):
        nid = str(node.get("id", f"Node {idx}"))
        cat = str(node.get("category", "Core Theme"))
        angle = (2 * math.pi * idx) / max(node_count, 1)
        radius_x = 1.45 if "Gap" in cat else (1.05 if "Method" in cat else 0.72)
        radius_y = 1.15 if "Gap" in cat else (0.85 if "Method" in cat else 0.62)
        positions[nid] = (radius_x * math.cos(angle), radius_y * math.sin(angle))

    edge_x: list[float | None] = []
    edge_y: list[float | None] = []
    for edge in edges:
        src = str(edge.get("source", ""))
        tgt = str(edge.get("target", ""))
        if src in positions and tgt in positions:
            x0, y0 = positions[src]
            x1, y1 = positions[tgt]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

    fig = go.Figure()

    if edge_x:
        fig.add_trace(
            go.Scatter(
                x=edge_x,
                y=edge_y,
                mode="lines",
                line=dict(width=1.2, color="rgba(132, 169, 140, 0.32)"),
                hoverinfo="none",
                showlegend=False,
            )
        )

    category_styles = {
        "Core Theme": ("#10B981", "Core Theme"),
        "Methodology": ("#84A98C", "Methodology"),
        "Research Gap": ("#C5A059", "Research Gap"),
    }

    for cat_key, (color_hex, legend_label) in category_styles.items():
        cat_nodes = [
            n for n in nodes
            if (
                ("Gap" in str(n.get("category", "")) and cat_key == "Research Gap")
                or ("Method" in str(n.get("category", "")) and cat_key == "Methodology")
                or (
                    "Gap" not in str(n.get("category", ""))
                    and "Method" not in str(n.get("category", ""))
                    and cat_key == "Core Theme"
                )
            )
        ]
        if not cat_nodes:
            continue

        xs = [positions[str(n["id"])][0] for n in cat_nodes]
        ys = [positions[str(n["id"])][1] for n in cat_nodes]
        labels = [str(n["id"]) for n in cat_nodes]
        sizes = [max(16, min(32, int(n.get("weight", 10)) * 2 + 6)) for n in cat_nodes]

        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="markers+text",
                name=legend_label,
                text=labels,
                textposition="top center",
                textfont=dict(color="#F4F1EA", size=11, family="Plus Jakarta Sans"),
                marker=dict(
                    size=sizes,
                    color="#111716",
                    line=dict(color=color_hex, width=2.5),
                ),
                hovertemplate="<b>%{text}</b><br>Category: " + legend_label + "<extra></extra>",
            )
        )

    fig.update_layout(
        height=430,
        margin=dict(l=24, r=24, t=28, b=36),
        paper_bgcolor="#111716",
        plot_bgcolor="#111716",
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            range=[-1.95, 1.95],
        ),
        yaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            range=[-1.55, 1.55],
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="right",
            x=1.0,
            font=dict(color="#E6ECEA", size=11),
            bgcolor="rgba(17, 23, 22, 0.85)",
        ),
    )
    return fig


def _is_enriched_gap_report(report: dict | None) -> bool:
    """Checks whether a gap report contains the upgraded provenance/student schema fields."""
    if not isinstance(report, dict) or not report:
        return False
    if report.get("corpus_scope") or report.get("interpretation_disclaimer"):
        return True
    for g in report.get("underexplored_areas", []):
        if isinstance(g, dict) and (g.get("evidence_basis") or g.get("student_explanation") or g.get("source_papers")):
            return True
    for opp in report.get("future_opportunities", []):
        if isinstance(opp, dict) and (opp.get("research_question") or opp.get("student_scope")):
            return True
    return False


# ==================================================
# PAGE HEADER
# ==================================================

page_header(
    eyebrow="MODULE 04 // FRONTIER INTELLIGENCE & DISCOVERY",
    title="Research Gap Explorer",
    description=(
        "Synthesize across your entire literature repository to detect underexplored problem spaces, "
        "recurring methodological limitations, empirical contradictions, and student-scoped study proposals."
    ),
    banner_variant="gaps",
)

papers = st.session_state.get("research_papers", [])
analyses = st.session_state.get("paper_analyses", {})
gap_report = st.session_state.get("research_gaps")

if len(papers) < 2:
    empty_state(
        title="At Least Two Publications Required",
        description=(
            "Cross-corpus gap detection requires two or more scholarly manuscripts in your library. "
            "Upload additional PDFs to map blind spots and conceptual connections."
        ),
        icon_name="gaps",
    )
    if st.button("Open Research Library", type="primary"):
        st.switch_page("pages/1_Research_Library.py")
    st.stop()


# ==================================================
# 01. CORPUS SCANNER & TRIGGER
# ==================================================

section_header(
    "01",
    "Corpus Frontier Scan",
    "Run cross-literature synthesis across all indexed publications in your workspace.",
)

info_col, action_col = st.columns([2.6, 1.2], gap="medium")

with info_col:
    synthesized_ready = sum(1 for p in papers if p.get("id") in analyses)
    has_v2_schema = _is_enriched_gap_report(gap_report)
    schema_badge = (
        status_badge("Evidence & Student Guide Active", "emerald")
        if (gap_report and has_v2_schema)
        else (status_badge("Legacy Report Cached · Re-Scan for Provenance", "gold") if gap_report else status_badge("Corpus Ready", "emerald"))
    )
    render_html(f"""
    <div style="
        background:#111716;
        border:1px solid #24332F;
        border-radius:10px;
        padding:13px 16px;
        display:flex;
        align-items:center;
        justify-content:space-between;
        flex-wrap:wrap;
        gap:10px;">
        <div style="color:#E6ECEA; font-size:13.5px;">
            Active Scope: <strong style="color:#F4F1EA;">{len(papers)} Publications</strong>
            <span style="color:#84A98C; margin-left:8px;">
                ({synthesized_ready} deeply synthesized, {len(papers) - synthesized_ready} full-text indexed)
            </span>
        </div>
        <div>
            {schema_badge}
        </div>
    </div>
    """)

with action_col:
    btn_text = "Re-Scan Research Gaps" if gap_report else "Discover Research Gaps"
    if st.button(btn_text, type="primary", use_container_width=True):
        with st.spinner("Mapping cross-corpus blind spots, contradictions, and topic topology..."):
            try:
                discovered = explore_research_gaps(papers, analyses)
                save_research_gaps(discovered)
                st.session_state["gap_scan_notice"] = "Research gap synthesis completed with provenance and student proposals."
                st.rerun()
            except AIEngineError as err:
                st.error(str(err))
            except Exception as exc:
                st.error(f"Unexpected gap discovery error: {exc}")

if "gap_scan_notice" in st.session_state:
    st.success(st.session_state.pop("gap_scan_notice"))

if not gap_report:
    empty_state(
        title="Ready to Map Literature Blind Spots",
        description=(
            "Click 'Discover Research Gaps' above to analyze recurring limitations, empirical "
            "contradictions, and high-priority opportunities across your library."
        ),
        icon_name="gaps",
    )
    st.stop()


# ==================================================
# 02. FRONTIER TELEMETRY, CORPUS SCOPE & EPISTEMIC NOTE
# ==================================================

underexplored = gap_report.get("underexplored_areas", [])
limitations = gap_report.get("systemic_limitations", [])
contradictions = gap_report.get("contradictions", [])
opportunities = gap_report.get("future_opportunities", [])

m1, m2, m3, m4 = st.columns(4, gap="medium")
with m1:
    metric_card("UNDEREXPLORED GAPS", f"{len(underexplored)}", "Identified problem frontiers", "#C5A059")
with m2:
    metric_card("SYSTEMIC LIMITATIONS", f"{len(limitations)}", "Cross-study constraints", "#84A98C")
with m3:
    metric_card("CONTRADICTIONS", f"{len(contradictions)}", "Empirical or conceptual tensions", "#10B981")
with m4:
    metric_card("STUDY PROPOSALS", f"{len(opportunities)}", "Actionable future directions", "#C5A059")

section_header(
    "02",
    "Literature Landscape & Topic Topology",
    "Macro-level maturity assessment, corpus boundary telemetry, and conceptual network.",
)

safe_landscape = html.escape(str(gap_report.get("landscape_summary", "")))
gen_time = html.escape(str(gap_report.get("generated_at", "")))

render_html(f"""
<div style="
    background:#111716;
    border:1px solid #24332F;
    border-left:3px solid #C5A059;
    border-radius:12px;
    padding:20px 24px;
    margin-bottom:14px;">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
        <span style="
            font-family:'JetBrains Mono', monospace;
            color:#C5A059;
            font-size:10.5px;
            letter-spacing:1.8px;
            font-weight:600;">
            STRATEGIC CORPUS ASSESSMENT
        </span>
        <span style="
            font-family:'JetBrains Mono', monospace;
            color:#6E827B;
            font-size:10.5px;">
            GENERATED {gen_time}
        </span>
    </div>
    <div style="color:#E6ECEA; font-size:14.5px; line-height:1.75;">
        {safe_landscape}
    </div>
</div>
""")

# Corpus Scope & Epistemic Note (shown when present in report, preserving legacy compatibility)
corpus_scope = gap_report.get("corpus_scope")
disclaimer_raw = str(gap_report.get("interpretation_disclaimer") or "").strip()

if isinstance(corpus_scope, dict) and corpus_scope:
    pub_count = int(corpus_scope.get("publication_count", gap_report.get("corpus_size", len(papers))) or 0)
    syn_count = int(corpus_scope.get("synthesized_count", 0) or 0)
    idx_count = int(corpus_scope.get("indexed_only_count", max(pub_count - syn_count, 0)) or 0)
    scope_lim = html.escape(str(corpus_scope.get("scope_limitation") or "").strip())

    scope_note_html = (
        f'<div style="color:#94A3B8; font-size:13px; line-height:1.6; margin-top:8px;">{scope_lim}</div>'
        if scope_lim
        else ""
    )

    render_html(f"""
    <div style="
        background:#0D1312;
        border:1px solid #24332F;
        border-radius:10px;
        padding:14px 18px;
        margin-bottom:12px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <span style="
                font-family:'JetBrains Mono', monospace;
                color:#84A98C;
                font-size:10.5px;
                letter-spacing:1.5px;
                font-weight:700;">
                CORPUS SCOPE TELEMETRY
            </span>
            <div style="display:flex; gap:8px; flex-wrap:wrap;">
                {status_badge(f"Total Publications: {pub_count}", "muted")}
                {status_badge(f"Deeply Synthesized: {syn_count}", "emerald")}
                {status_badge(f"Indexed Full-Text: {idx_count}", "blue")}
            </div>
        </div>
        {scope_note_html}
    </div>
    """)

if disclaimer_raw:
    render_html(f"""
    <div style="
        background:rgba(16, 185, 129, 0.06);
        border:1px solid #24332F;
        border-left:3px solid #C5A059;
        border-radius:10px;
        padding:12px 16px;
        margin-bottom:18px;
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

network_fig = _build_topic_network_figure(gap_report.get("topic_network", {}))
if network_fig is not None:
    with st.container(border=True):
        st.plotly_chart(network_fig, use_container_width=True, config={"displayModeBar": False})


# ==================================================
# 03. UNDEREXPLORED RESEARCH FRONTIERS
# ==================================================

section_header(
    "03",
    "Underexplored Research Areas",
    "High-value theoretical and empirical spaces left unaddressed by existing literature, tagged by evidence provenance.",
)

if underexplored:
    g_cols = st.columns(2, gap="medium")
    for idx, gap in enumerate(underexplored):
        g_title = html.escape(str(gap.get("title", "Unexplored Frontier")))
        severity = str(gap.get("severity", "High")).strip()
        sev_badge = (
            status_badge(f"{severity} Priority", "gold")
            if severity.lower() == "high"
            else status_badge(f"{severity} Priority", "emerald")
        )
        ev_basis = str(gap.get("evidence_basis") or "").strip()
        prov_badge = _provenance_badge(ev_basis)

        g_desc = html.escape(str(gap.get("description", "")))
        g_ev = html.escape(str(gap.get("supporting_evidence", "")))
        g_student = html.escape(str(gap.get("student_explanation") or "").strip())
        source_pills_html = _render_source_pills(gap.get("source_papers", []))

        student_block_html = ""
        if g_student:
            student_block_html = f"""
            <div style="
                background:rgba(16, 185, 129, 0.06);
                border-left:2px solid #10B981;
                padding:9px 12px;
                border-radius:0 8px 8px 0;
                color:#E6ECEA;
                font-size:12.8px;
                line-height:1.58;
                margin-bottom:10px;">
                <span style="
                    font-family:'JetBrains Mono', monospace;
                    color:#10B981;
                    font-size:10px;
                    letter-spacing:1.2px;
                    display:block;
                    margin-bottom:3px;">
                    WHY THIS MATTERS FOR STUDENTS
                </span>
                {g_student}
            </div>
            """

        with g_cols[idx % 2]:
            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-top:2px solid #C5A059;
                border-radius:12px;
                padding:18px 20px;
                margin-bottom:14px;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:10px; flex-wrap:wrap;">
                    <div style="
                        font-family:'Cormorant Garamond', Georgia, serif;
                        color:#F4F1EA;
                        font-size:21px;
                        font-weight:600;
                        line-height:1.25;">
                        {g_title}
                    </div>
                    <div style="display:flex; gap:6px; flex-wrap:wrap; flex-shrink:0;">
                        {prov_badge}
                        {sev_badge}
                    </div>
                </div>
                <div style="color:#E6ECEA; font-size:13.5px; line-height:1.65; margin-bottom:12px;">
                    {g_desc}
                </div>
                {student_block_html}
                <div style="
                    background:#0D1312;
                    border-left:2px solid #2F5247;
                    padding:9px 12px;
                    border-radius:0 8px 8px 0;
                    color:#9FB0AA;
                    font-size:12.5px;
                    line-height:1.55;">
                    <span style="
                        font-family:'JetBrains Mono', monospace;
                        color:#84A98C;
                        font-size:10px;
                        letter-spacing:1.2px;
                        display:block;
                        margin-bottom:3px;">
                        CORPUS BOUNDARY EVIDENCE
                    </span>
                    {g_ev}
                    {source_pills_html}
                </div>
            </div>
            """)
else:
    st.info("No underexplored frontiers were flagged in this scan.")


# ==================================================
# 04. SYSTEMIC LIMITATIONS & CONTRADICTIONS
# ==================================================

section_header(
    "04",
    "Systemic Limitations & Cross-Study Contradictions",
    "Recurring methodological bottlenecks and comparability-checked empirical divergences across papers.",
)

lim_col, con_col = st.columns(2, gap="large")

with lim_col:
    render_html("""
    <div style="
        font-family:'JetBrains Mono', monospace;
        color:#84A98C;
        font-size:11px;
        letter-spacing:1.6px;
        margin-bottom:10px;">
        RECURRING METHODOLOGICAL LIMITATIONS
    </div>
    """)
    for lim in limitations:
        theme = html.escape(str(lim.get("theme", "Limitation")))
        impact = html.escape(str(lim.get("impact", "")))
        lim_basis = str(lim.get("evidence_basis") or "").strip()
        lim_badge = _provenance_badge(lim_basis)
        lim_student = html.escape(str(lim.get("student_explanation") or "").strip())

        affected = lim.get("affected_papers", [])
        source_papers = lim.get("source_papers") if isinstance(lim.get("source_papers"), list) else []
        display_papers = source_papers if source_papers else affected

        affected_pills = "".join(
            f"""
            <span style="
                display:inline-block;
                background:#161F1D;
                border:1px solid #24332F;
                color:#9FB0AA;
                font-family:'JetBrains Mono', monospace;
                font-size:10px;
                padding:3px 8px;
                border-radius:5px;
                margin:4px 5px 0 0;">
                {html.escape(str(p)[:52])}
            </span>
            """
            for p in display_papers
            if str(p).strip()
        )

        lim_student_html = ""
        if lim_student:
            lim_student_html = f"""
            <div style="
                background:#0D1312;
                border-left:2px solid #10B981;
                padding:8px 11px;
                border-radius:0 6px 6px 0;
                color:#CBD5E1;
                font-size:12.5px;
                line-height:1.55;
                margin-bottom:8px;">
                <strong style="color:#10B981; font-family:'JetBrains Mono', monospace; font-size:10px;">STUDENT TAKEAWAY:</strong>
                {lim_student}
            </div>
            """

        render_html(f"""
        <div style="
            background:#111716;
            border:1px solid #24332F;
            border-radius:10px;
            padding:16px 18px;
            margin-bottom:12px;">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px; margin-bottom:6px; flex-wrap:wrap;">
                <div style="color:#F4F1EA; font-size:14.5px; font-weight:600;">
                    {theme}
                </div>
                <div>{lim_badge}</div>
            </div>
            <div style="color:#9FB0AA; font-size:13px; line-height:1.6; margin-bottom:8px;">
                {impact}
            </div>
            {lim_student_html}
            <div>{affected_pills}</div>
        </div>
        """)

with con_col:
    render_html("""
    <div style="
        font-family:'JetBrains Mono', monospace;
        color:#C5A059;
        font-size:11px;
        letter-spacing:1.6px;
        margin-bottom:10px;">
        CROSS-STUDY DIVERGENCES &amp; COMPARABILITY CHECK
    </div>
    """)
    if contradictions:
        for con in contradictions:
            topic = html.escape(str(con.get("topic", "Contested Finding")))
            perspectives = html.escape(str(con.get("perspectives", "")))
            comp_check = str(con.get("comparability_check") or "").strip()
            comp_badge, border_hex = _comparability_badge(comp_check)

            shared_c = html.escape(str(con.get("shared_constructs") or "").strip())
            diff_ctx = html.escape(str(con.get("differing_contexts") or "").strip())
            interp = html.escape(str(con.get("interpretation") or "").strip())

            is_insufficient = "insufficient" in comp_check.lower()
            caution_banner = ""
            if is_insufficient:
                caution_banner = """
                <div style="
                    background:rgba(148, 163, 184, 0.08);
                    border:1px solid rgba(148, 163, 184, 0.25);
                    border-radius:6px;
                    padding:6px 10px;
                    color:#94A3B8;
                    font-size:11.5px;
                    margin-bottom:8px;">
                    Note: Available corpus evidence is insufficient to confirm a direct empirical contradiction.
                </div>
                """

            details_rows = []
            if shared_c:
                details_rows.append(
                    f"<div style='margin-bottom:5px;'><strong style='color:#84A98C; font-family:\"JetBrains Mono\",monospace; font-size:10px;'>SHARED CONSTRUCTS:</strong> <span style='color:#CBD5E1;'>{shared_c}</span></div>"
                )
            if diff_ctx:
                details_rows.append(
                    f"<div style='margin-bottom:5px;'><strong style='color:#C5A059; font-family:\"JetBrains Mono\",monospace; font-size:10px;'>DIFFERING CONTEXTS:</strong> <span style='color:#CBD5E1;'>{diff_ctx}</span></div>"
                )
            if interp:
                details_rows.append(
                    f"<div><strong style='color:#10B981; font-family:\"JetBrains Mono\",monospace; font-size:10px;'>INTERPRETATION:</strong> <span style='color:#E6ECEA;'>{interp}</span></div>"
                )

            comp_block_html = ""
            if details_rows:
                comp_block_html = f"""
                <div style="
                    background:#0D1312;
                    border-left:2px solid {border_hex};
                    padding:9px 12px;
                    margin-top:10px;
                    border-radius:0 8px 8px 0;
                    font-size:12.5px;
                    line-height:1.55;">
                    {''.join(details_rows)}
                </div>
                """

            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-left:3px solid {border_hex};
                border-radius:10px;
                padding:16px 18px;
                margin-bottom:12px;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px; margin-bottom:6px; flex-wrap:wrap;">
                    <div style="color:#F4F1EA; font-size:14.5px; font-weight:600;">
                        {topic}
                    </div>
                    <div>{comp_badge}</div>
                </div>
                {caution_banner}
                <div style="color:#E6ECEA; font-size:13px; line-height:1.65;">
                    {perspectives}
                </div>
                {comp_block_html}
            </div>
            """)
    else:
        st.info("No direct empirical contradictions were detected across the selected corpus.")


# ==================================================
# 05. STUDENT-ORIENTED FUTURE RESEARCH PROPOSALS & EXPORT
# ==================================================

section_header(
    "05",
    "Actionable Future Research Proposals",
    "Concrete follow-up study designs with testable research questions, data requirements, and realistic student scope.",
)

for idx, opp in enumerate(opportunities, start=1):
    p_title = html.escape(str(opp.get("proposal_title", f"Research Proposal {idx}")))
    p_rq = html.escape(str(opp.get("research_question") or "").strip())
    p_obj = html.escape(str(opp.get("research_objective") or "").strip())
    p_meth = html.escape(str(opp.get("proposed_methodology", "")))
    p_data = html.escape(str(opp.get("data_requirements") or "").strip())
    p_feas = html.escape(str(opp.get("feasibility_notes") or "").strip())
    p_impact = html.escape(str(opp.get("expected_impact", "")))
    p_scope = str(opp.get("student_scope") or "").strip()
    scope_badge_html = _student_scope_badge(p_scope)

    rq_block = ""
    if p_rq:
        rq_block = f"""
        <div style="
            background:#0D1312;
            border-left:2px solid #C5A059;
            padding:10px 14px;
            border-radius:0 8px 8px 0;
            margin-bottom:10px;">
            <span style="
                font-family:'JetBrains Mono', monospace;
                color:#C5A059;
                font-size:10px;
                letter-spacing:1.2px;
                display:block;
                margin-bottom:3px;">
                RESEARCH QUESTION
            </span>
            <div style="color:#F8FAFC; font-size:14px; font-weight:600; line-height:1.55;">
                {p_rq}
            </div>
        </div>
        """

    obj_html = (
        f"<div style='color:#E6ECEA; font-size:13.5px; line-height:1.65; margin-bottom:8px;'><strong style='color:#10B981;'>Research Objective:</strong> {p_obj}</div>"
        if p_obj
        else ""
    )
    data_html = (
        f"<div style='color:#E6ECEA; font-size:13.5px; line-height:1.65; margin-bottom:8px;'><strong style='color:#38BDF8;'>Data Requirements:</strong> {p_data}</div>"
        if p_data
        else ""
    )
    feas_html = (
        f"<div style='color:#CBD5E1; font-size:13px; line-height:1.6; margin-bottom:8px;'><strong style='color:#84A98C;'>Feasibility Assessment:</strong> {p_feas}</div>"
        if p_feas
        else ""
    )

    render_html(f"""
    <div style="
        background:#111716;
        border:1px solid #24332F;
        border-left:3px solid #10B981;
        border-radius:12px;
        padding:18px 22px;
        margin-bottom:14px;">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:6px; flex-wrap:wrap;">
            <span style="
                font-family:'JetBrains Mono', monospace;
                color:#10B981;
                font-size:10.5px;
                letter-spacing:1.5px;">
                PROPOSAL 0{idx}
            </span>
            <div>{scope_badge_html}</div>
        </div>
        <div style="
            color:#F8FAFC;
            font-size:20px;
            font-weight:700;
            margin-bottom:10px;">
            {p_title}
        </div>
        {rq_block}
        {obj_html}
        <div style="color:#E6ECEA; font-size:13.5px; line-height:1.65; margin-bottom:8px;">
            <strong style="color:#84A98C;">Recommended Methodology:</strong> {p_meth}
        </div>
        {data_html}
        {feas_html}
        <div style="color:#9FB0AA; font-size:13px; line-height:1.6;">
            <strong style="color:#C5A059;">Expected Impact:</strong> {p_impact}
        </div>
    </div>
    """)

# Build structured CSV & Markdown exports alongside Word (.doc)
gap_csv_rows = []
for g in underexplored:
    gap_csv_rows.append(
        {
            "Category": "Underexplored Frontier",
            "Priority_or_Scope": g.get("severity", "High"),
            "Provenance": g.get("evidence_basis", ""),
            "Title": g.get("title", ""),
            "Details": g.get("description", ""),
            "Student_Explanation": g.get("student_explanation", ""),
            "Source_Papers": "; ".join(str(s) for s in (g.get("source_papers") or [])),
            "Evidence_or_Impact": g.get("supporting_evidence", ""),
        }
    )
for lim in limitations:
    gap_csv_rows.append(
        {
            "Category": "Systemic Limitation",
            "Priority_or_Scope": "Corpus-Wide",
            "Provenance": lim.get("evidence_basis", ""),
            "Title": lim.get("theme", ""),
            "Details": lim.get("impact", ""),
            "Student_Explanation": lim.get("student_explanation", ""),
            "Source_Papers": "; ".join(str(s) for s in (lim.get("source_papers") or lim.get("affected_papers") or [])),
            "Evidence_or_Impact": lim.get("impact", ""),
        }
    )
for con in contradictions:
    gap_csv_rows.append(
        {
            "Category": "Cross-Study Divergence",
            "Priority_or_Scope": con.get("comparability_check", ""),
            "Provenance": con.get("shared_constructs", ""),
            "Title": con.get("topic", ""),
            "Details": con.get("perspectives", ""),
            "Student_Explanation": con.get("interpretation", ""),
            "Source_Papers": con.get("differing_contexts", ""),
            "Evidence_or_Impact": con.get("interpretation", ""),
        }
    )
for opp in opportunities:
    gap_csv_rows.append(
        {
            "Category": "Future Research Proposal",
            "Priority_or_Scope": opp.get("student_scope", "Actionable"),
            "Provenance": opp.get("research_question", ""),
            "Title": opp.get("proposal_title", ""),
            "Details": opp.get("proposed_methodology", ""),
            "Student_Explanation": opp.get("research_objective", ""),
            "Source_Papers": opp.get("data_requirements", ""),
            "Evidence_or_Impact": f"{opp.get('feasibility_notes', '')} | {opp.get('expected_impact', '')}".strip(" |"),
        }
    )
df_gaps_export = pd.DataFrame(gap_csv_rows)

md_lines = [
    "# ResearchLens AI — Frontier Research Gap Report",
    f"**Generated:** {gap_report.get('generated_at', '')}",
    "",
    "## Strategic Landscape Summary",
    str(gap_report.get("landscape_summary", "")),
]
if disclaimer_raw:
    md_lines.extend(["", f"> **Epistemic Note:** {disclaimer_raw}"])

md_lines.extend(["", "## Underexplored Research Areas"])
for g in underexplored:
    basis_tag = f" [{g.get('evidence_basis')}]" if g.get("evidence_basis") else ""
    md_lines.append(f"- **{g.get('title')}** ({g.get('severity')}{basis_tag}): {g.get('description')}")
    if g.get("student_explanation"):
        md_lines.append(f"  - *Why This Matters for Students:* {g.get('student_explanation')}")
    if g.get("source_papers"):
        md_lines.append(f"  - *Source Papers:* {', '.join(str(s) for s in g.get('source_papers', []))}")

md_lines.extend(["", "## Systemic Limitations"])
for lim in limitations:
    basis_tag = f" [{lim.get('evidence_basis')}]" if lim.get("evidence_basis") else ""
    md_lines.append(f"- **{lim.get('theme')}**{basis_tag}: {lim.get('impact')}")
    if lim.get("student_explanation"):
        md_lines.append(f"  - *Student Takeaway:* {lim.get('student_explanation')}")

md_lines.extend(["", "## Cross-Study Divergences & Comparability Check"])
for con in contradictions:
    comp_tag = f" [{con.get('comparability_check')}]" if con.get("comparability_check") else ""
    md_lines.append(f"- **{con.get('topic')}**{comp_tag}: {con.get('perspectives')}")
    if con.get("interpretation"):
        md_lines.append(f"  - *Interpretation:* {con.get('interpretation')}")

md_lines.append("\n## Future Research Proposals")
for opp in opportunities:
    scope_tag = f" ({opp.get('student_scope')})" if opp.get("student_scope") else ""
    rq_line = f" | *RQ:* {opp.get('research_question')}" if opp.get("research_question") else ""
    obj_line = f" | *Objective:* {opp.get('research_objective')}" if opp.get("research_objective") else ""
    data_line = f" | *Data:* {opp.get('data_requirements')}" if opp.get("data_requirements") else ""
    feas_line = f" | *Feasibility:* {opp.get('feasibility_notes')}" if opp.get("feasibility_notes") else ""
    md_lines.append(
        f"- **{opp.get('proposal_title')}**{scope_tag}: {opp.get('proposed_methodology')}{rq_line}{obj_line}{data_line}{feas_line} *(Impact: {opp.get('expected_impact')})*"
    )

# Build clean Word-compatible .doc HTML report (opens natively in Microsoft Word & Google Docs)
doc_gaps_html = "".join(
    f"<h3>{html.escape(str(g.get('title', '')))} ({html.escape(str(g.get('severity', '')))} Priority"
    + (f" — {html.escape(str(g.get('evidence_basis')))}" if g.get("evidence_basis") else "")
    + ")</h3>"
    f"<p>{html.escape(str(g.get('description', '')))}</p>"
    + (f"<p><strong>Why This Matters for Students:</strong> {html.escape(str(g.get('student_explanation')))}</p>" if g.get("student_explanation") else "")
    + f"<p><em>Boundary Evidence:</em> {html.escape(str(g.get('supporting_evidence', '')))}</p>"
    + (f"<p><em>Source Papers:</em> {html.escape(', '.join(str(s) for s in g.get('source_papers', [])))}</p>" if g.get("source_papers") else "")
    for g in underexplored
)
doc_limits_html = "".join(
    f"<li><strong>{html.escape(str(l.get('theme', '')))}</strong>"
    + (f" <em>[{html.escape(str(l.get('evidence_basis')))}]</em>" if l.get("evidence_basis") else "")
    + f": {html.escape(str(l.get('impact', '')))}"
    + (f"<br><em>Student Takeaway:</em> {html.escape(str(l.get('student_explanation')))}" if l.get("student_explanation") else "")
    + "</li>"
    for l in limitations
)
doc_contradictions_html = "".join(
    f"<li><strong>{html.escape(str(c.get('topic', '')))}</strong>"
    + (f" <em>[{html.escape(str(c.get('comparability_check')))}]</em>" if c.get("comparability_check") else "")
    + f": {html.escape(str(c.get('perspectives', '')))}"
    + (f"<br><em>Shared Constructs:</em> {html.escape(str(c.get('shared_constructs')))}" if c.get("shared_constructs") else "")
    + (f"<br><em>Differing Contexts:</em> {html.escape(str(c.get('differing_contexts')))}" if c.get("differing_contexts") else "")
    + (f"<br><em>Interpretation:</em> {html.escape(str(c.get('interpretation')))}" if c.get("interpretation") else "")
    + "</li>"
    for c in contradictions
) or "<li>No direct empirical contradictions detected.</li>"
doc_proposals_html = "".join(
    f"<h3>{i}. {html.escape(str(opp.get('proposal_title', '')))}"
    + (f" ({html.escape(str(opp.get('student_scope')))})" if opp.get("student_scope") else "")
    + "</h3>"
    + (f"<p><strong>Research Question:</strong> {html.escape(str(opp.get('research_question')))}</p>" if opp.get("research_question") else "")
    + (f"<p><strong>Research Objective:</strong> {html.escape(str(opp.get('research_objective')))}</p>" if opp.get("research_objective") else "")
    + f"<p><strong>Recommended Design:</strong> {html.escape(str(opp.get('proposed_methodology', '')))}</p>"
    + (f"<p><strong>Data Requirements:</strong> {html.escape(str(opp.get('data_requirements')))}</p>" if opp.get("data_requirements") else "")
    + (f"<p><strong>Feasibility Assessment:</strong> {html.escape(str(opp.get('feasibility_notes')))}</p>" if opp.get("feasibility_notes") else "")
    + f"<p><strong>Expected Impact:</strong> {html.escape(str(opp.get('expected_impact', '')))}</p>"
    for i, opp in enumerate(opportunities, start=1)
)

word_doc_html = f"""
<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word' xmlns='http://www.w3.org/TR/REC-html40'>
<head><meta charset='utf-8'><title>ResearchLens AI — Frontier Research Gap Report</title>
<style>
  body {{ font-family: Calibri, Arial, sans-serif; color: #1E293B; line-height: 1.55; margin: 36px; }}
  h1 {{ color: #065F46; border-bottom: 2px solid #10B981; padding-bottom: 8px; }}
  h2 {{ color: #0F172A; margin-top: 24px; border-bottom: 1px solid #CBD5E1; padding-bottom: 4px; }}
  h3 {{ color: #047857; margin-bottom: 4px; }}
  .meta {{ color: #64748B; font-size: 11pt; margin-bottom: 18px; }}
</style>
</head>
<body>
  <h1>ResearchLens AI — Frontier Research Gap Report</h1>
  <div class="meta">Generated: {html.escape(str(gap_report.get('generated_at', '')))} &nbsp;|&nbsp; Corpus Size: {len(papers)} Manuscripts</div>
  <h2>1. Strategic Landscape Summary</h2>
  <p>{html.escape(str(gap_report.get('landscape_summary', '')))}</p>
  <h2>2. Underexplored Research Areas</h2>
  {doc_gaps_html}
  <h2>3. Systemic Limitations</h2>
  <ul>{doc_limits_html}</ul>
  <h2>4. Cross-Study Contradictions</h2>
  <ul>{doc_contradictions_html}</ul>
  <h2>5. Actionable Future Research Proposals</h2>
  {doc_proposals_html}
</body>
</html>
"""

ex1, ex2, ex3 = st.columns(3, gap="medium")
with ex1:
    st.download_button(
        label="Export Gaps & Proposals (CSV)",
        data=df_gaps_export.to_csv(index=False).encode("utf-8"),
        file_name="researchlens_frontier_gaps.csv",
        mime="text/csv",
        use_container_width=True,
    )
with ex2:
    st.download_button(
        label="Export Research Brief (Markdown)",
        data="\n".join(md_lines).encode("utf-8"),
        file_name="researchlens_frontier_brief.md",
        mime="text/markdown",
        use_container_width=True,
    )
with ex3:
    st.download_button(
        label="Export Word Report (DOC)",
        data=word_doc_html.encode("utf-8"),
        file_name="researchlens_frontier_report.doc",
        mime="application/msword",
        use_container_width=True,
    )