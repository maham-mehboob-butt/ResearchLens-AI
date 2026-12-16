"""
ResearchLens AI — Module 04: Research Gap Explorer.
Cross-corpus frontier discovery, systemic limitation detection, empirical contradiction
mapping, and interactive Plotly topic relationship network visualization.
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

    # Deterministic concentric-elliptical layout for crisp legibility without external physics libs
    positions: dict[str, tuple[float, float]] = {}
    for idx, node in enumerate(nodes):
        nid = str(node.get("id", f"Node {idx}"))
        cat = str(node.get("category", "Core Theme"))
        angle = (2 * math.pi * idx) / max(node_count, 1)
        radius_x = 1.45 if "Gap" in cat else (1.05 if "Method" in cat else 0.72)
        radius_y = 1.15 if "Gap" in cat else (0.85 if "Method" in cat else 0.62)
        positions[nid] = (radius_x * math.cos(angle), radius_y * math.sin(angle))

    # Build edge segments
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


# ==================================================
# PAGE HEADER
# ==================================================

page_header(
    eyebrow="MODULE 04 // FRONTIER INTELLIGENCE & DISCOVERY",
    title="Research Gap Explorer",
    description=(
        "Synthesize across your entire literature repository to detect underexplored problem spaces, "
        "recurring methodological limitations, empirical contradictions, and future study vectors."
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
            {status_badge("Corpus Ready", "emerald")}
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
                gap_report = discovered
                st.success("Research gap synthesis completed and archived.")
            except AIEngineError as err:
                st.error(str(err))
            except Exception as exc:
                st.error(f"Unexpected gap discovery error: {exc}")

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
# 02. FRONTIER TELEMETRY & LANDSCAPE OVERVIEW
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
    "Macro-level maturity assessment and conceptual network connecting themes and gaps.",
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
    margin-bottom:18px;">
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
    "High-value theoretical and empirical spaces left unaddressed by existing literature.",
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
        g_desc = html.escape(str(gap.get("description", "")))
        g_ev = html.escape(str(gap.get("supporting_evidence", "")))

        with g_cols[idx % 2]:
            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-top:2px solid #C5A059;
                border-radius:12px;
                padding:18px 20px;
                margin-bottom:14px;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:10px;">
                    <div style="
                        font-family:'Cormorant Garamond', Georgia, serif;
                        color:#F4F1EA;
                        font-size:21px;
                        font-weight:600;
                        line-height:1.25;">
                        {g_title}
                    </div>
                    <div style="flex-shrink:0;">{sev_badge}</div>
                </div>
                <div style="color:#E6ECEA; font-size:13.5px; line-height:1.65; margin-bottom:12px;">
                    {g_desc}
                </div>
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
    "Recurring methodological bottlenecks and conflicting empirical findings across papers.",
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
        affected = lim.get("affected_papers", [])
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
                {html.escape(str(p)[:38])}
            </span>
            """
            for p in affected
        )
        render_html(f"""
        <div style="
            background:#111716;
            border:1px solid #24332F;
            border-radius:10px;
            padding:16px 18px;
            margin-bottom:12px;">
            <div style="color:#F4F1EA; font-size:14.5px; font-weight:600; margin-bottom:6px;">
                {theme}
            </div>
            <div style="color:#9FB0AA; font-size:13px; line-height:1.6; margin-bottom:8px;">
                {impact}
            </div>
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
        EMPIRICAL &amp; THEORETICAL CONTRADICTIONS
    </div>
    """)
    if contradictions:
        for con in contradictions:
            topic = html.escape(str(con.get("topic", "Contested Finding")))
            perspectives = html.escape(str(con.get("perspectives", "")))
            render_html(f"""
            <div style="
                background:#111716;
                border:1px solid #24332F;
                border-left:2px solid #C5A059;
                border-radius:10px;
                padding:16px 18px;
                margin-bottom:12px;">
                <div style="color:#F4F1EA; font-size:14.5px; font-weight:600; margin-bottom:6px;">
                    {topic}
                </div>
                <div style="color:#E6ECEA; font-size:13px; line-height:1.65;">
                    {perspectives}
                </div>
            </div>
            """)
    else:
        st.info("No direct empirical contradictions were detected across the selected corpus.")


# ==================================================
# 05. FUTURE RESEARCH PROPOSALS & EXPORT
# ==================================================

section_header(
    "05",
    "Actionable Future Research Proposals",
    "Concrete follow-up study designs synthesized from identified corpus gaps.",
)

for idx, opp in enumerate(opportunities, start=1):
    p_title = html.escape(str(opp.get("proposal_title", f"Research Proposal {idx}")))
    p_meth = html.escape(str(opp.get("proposed_methodology", "")))
    p_impact = html.escape(str(opp.get("expected_impact", "")))

    render_html(f"""
    <div style="
        background:#111716;
        border:1px solid #24332F;
        border-left:3px solid #10B981;
        border-radius:12px;
        padding:18px 22px;
        margin-bottom:12px;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#10B981;
            font-size:10.5px;
            letter-spacing:1.5px;
            margin-bottom:6px;">
            PROPOSAL 0{idx}
        </div>
        <div style="
            color:#F8FAFC;
            font-size:20px;
            font-weight:700;
            margin-bottom:10px;">
            {p_title}
        </div>
        <div style="color:#E6ECEA; font-size:13.5px; line-height:1.65; margin-bottom:8px;">
            <strong style="color:#84A98C;">Recommended Design:</strong> {p_meth}
        </div>
        <div style="color:#9FB0AA; font-size:13px; line-height:1.6;">
            <strong style="color:#C5A059;">Expected Impact:</strong> {p_impact}
        </div>
    </div>
    """)

# Build structured CSV & Markdown exports alongside JSON
gap_csv_rows = []
for g in underexplored:
    gap_csv_rows.append(
        {
            "Category": "Underexplored Frontier",
            "Priority": g.get("severity", "High"),
            "Title": g.get("title", ""),
            "Details": g.get("description", ""),
            "Evidence_or_Impact": g.get("supporting_evidence", ""),
        }
    )
for opp in opportunities:
    gap_csv_rows.append(
        {
            "Category": "Future Research Proposal",
            "Priority": "Actionable",
            "Title": opp.get("proposal_title", ""),
            "Details": opp.get("proposed_methodology", ""),
            "Evidence_or_Impact": opp.get("expected_impact", ""),
        }
    )
df_gaps_export = pd.DataFrame(gap_csv_rows)

md_lines = [
    "# ResearchLens AI — Frontier Research Gap Report",
    f"**Generated:** {gap_report.get('generated_at', '')}",
    "",
    "## Strategic Landscape Summary",
    str(gap_report.get("landscape_summary", "")),
    "",
    "## Underexplored Research Areas",
]
for g in underexplored:
    md_lines.append(f"- **{g.get('title')}** ({g.get('severity')}): {g.get('description')}")
md_lines.append("\n## Future Research Proposals")
for opp in opportunities:
    md_lines.append(f"- **{opp.get('proposal_title')}**: {opp.get('proposed_methodology')} *(Impact: {opp.get('expected_impact')})*")

# Build clean Word-compatible .doc HTML report (opens natively in Microsoft Word & Google Docs)
doc_gaps_html = "".join(
    f"<h3>{html.escape(str(g.get('title', '')))} ({html.escape(str(g.get('severity', '')))} Priority)</h3>"
    f"<p>{html.escape(str(g.get('description', '')))}</p>"
    f"<p><em>Boundary Evidence:</em> {html.escape(str(g.get('supporting_evidence', '')))}</p>"
    for g in underexplored
)
doc_limits_html = "".join(
    f"<li><strong>{html.escape(str(l.get('theme', '')))}:</strong> {html.escape(str(l.get('impact', '')))}</li>"
    for l in limitations
)
doc_contradictions_html = "".join(
    f"<li><strong>{html.escape(str(c.get('topic', '')))}:</strong> {html.escape(str(c.get('perspectives', '')))}</li>"
    for c in contradictions
) or "<li>No direct empirical contradictions detected.</li>"
doc_proposals_html = "".join(
    f"<h3>{i}. {html.escape(str(opp.get('proposal_title', '')))}</h3>"
    f"<p><strong>Recommended Design:</strong> {html.escape(str(opp.get('proposed_methodology', '')))}</p>"
    f"<p><strong>Expected Impact:</strong> {html.escape(str(opp.get('expected_impact', '')))}</p>"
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