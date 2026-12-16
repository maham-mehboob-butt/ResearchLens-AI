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
            st.success("Comparative synthesis completed and archived.")
        except AIEngineError as err:
            st.error(str(err))
        except Exception as exc:
            st.error(f"Unexpected comparative synthesis error: {exc}")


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