"""
ResearchLens AI — Overview & Research Command Center.
Includes:
- LaunchVault-style Researcher Login / Account Creation / Guest Access gate
- Interactive HTML5 Glitter Particle-Wave Canvas (responds to hover & click)
- Responsive floating top pill navbar (Desktop & Mobile optimized)
- Provenance Verification System, Keynote Telemetry & 4-Step Interactive Switcher
"""

import html
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go

from ui.theme import apply_theme
from ui.assets import get_icon, hero_scientific_visual, interactive_glitter_canvas_html, PAGE_FAVICON_SVG
from ui.components import (
    render_sidebar,
    status_badge,
    empty_state,
    render_html,
)
from services.auth import (
    get_current_user,
    set_current_user,
    authenticate_user,
    register_user,
    sign_in_guest,
)
from services.storage import init_workspace_state


st.set_page_config(
    page_title="ResearchLens AI | Verified Academic Research Intelligence",
    page_icon=PAGE_FAVICON_SVG,
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_theme()


# ==================================================
# AUTHENTICATION GATE (LAUNCHVAULT-STYLE LOGIN / SIGN UP)
# ==================================================

current_user = get_current_user()

if not current_user:
    logo_svg = get_icon("logo", size=26)
    render_html(f"""
    <div style="text-align:center; padding: 20px 10px 6px 10px;">
        <div style="display:inline-flex; align-items:center; gap:10px; margin-bottom:14px;">
            {logo_svg}
            <span style="font-size:20px; font-weight:800; color:#F8FAFC; letter-spacing:-0.03em;">
                ResearchLens AI
            </span>
        </div>
        <h1 style="
            font-family:'Plus Jakarta Sans', sans-serif;
            color:#F8FAFC;
            font-size:clamp(32px, 6vw, 54px);
            font-weight:800;
            line-height:1.08;
            letter-spacing:-0.045em;
            max-width:760px;
            margin:0 auto 12px auto;">
            Your research workspace. <span style="color:#10B981;">Every claim sourced.</span>
        </h1>
        <p style="
            color:#94A3B8;
            font-size:15px;
            max-width:540px;
            margin:0 auto 8px auto;
            line-height:1.55;">
            Sign in to access your private literature repository, or launch an instant researcher workspace.
        </p>
    </div>
    """)

    components.html(interactive_glitter_canvas_html(), height=120)

    _, auth_col, _ = st.columns([1.05, 1.3, 1.05])
    with auth_col:
        with st.container(border=True):
            tab_login, tab_signup = st.tabs(["Sign In", "Create Free Account"])

            with tab_login:
                with st.form("login_form"):
                    login_email = st.text_input("Academic or Personal Email", placeholder="scholar@university.edu")
                    login_pass = st.text_input("Password", type="password", placeholder="••••••••")
                    submitted_login = st.form_submit_button("Sign In to Workspace", type="primary", use_container_width=True)
                    if submitted_login:
                        ok, msg, profile = authenticate_user(login_email, login_pass)
                        if ok and profile:
                            set_current_user(profile)
                            st.rerun()
                        else:
                            st.error(msg)

            with tab_signup:
                with st.form("signup_form"):
                    reg_name = st.text_input("Full Name", placeholder="Dr. Maya Lin")
                    reg_email = st.text_input("Email Address (.edu unlocks Academic Scholar badge)", placeholder="maya@stanford.edu")
                    reg_pass = st.text_input("Create Password (min. 6 chars)", type="password", placeholder="••••••••")
                    submitted_reg = st.form_submit_button("Create Researcher Account", type="primary", use_container_width=True)
                    if submitted_reg:
                        ok, msg, profile = register_user(reg_name, reg_email, reg_pass)
                        if ok and profile:
                            set_current_user(profile)
                            st.rerun()
                        else:
                            st.error(msg)

            st.markdown("---")
            if st.button("Continue with Instant Guest Workspace →", use_container_width=True):
                set_current_user(sign_in_guest())
                st.rerun()

    st.stop()


# ==================================================
# AUTHENTICATED WORKSPACE INITIALIZATION
# ==================================================

init_workspace_state()
render_sidebar()

papers = st.session_state.get("research_papers", [])
analyses = st.session_state.get("paper_analyses", {})
comparisons = st.session_state.get("comparative_reports", [])

total_papers = len(papers)
total_pages = sum(int(p.get("page_count", 0) or 0) for p in papers)
total_words = sum(int(p.get("word_count", 0) or 0) for p in papers)
analysed_count = len(analyses)
coverage_pct = round((analysed_count / total_papers) * 100) if total_papers else 0
total_quotes = sum(len(a.get("page_evidence", [])) for a in analyses.values())


# ==================================================
# SECTION 1: LAUNCHVAULT HERO + INTERACTIVE GLITTER WAVE
# ==================================================

is_guest = current_user.get("user_id") == "default_workspace"
user_role = html.escape(current_user.get("role", "Researcher"))
user_name = html.escape(current_user.get("name", "Researcher"))
pill_banner = (
    "Guest Sandbox Workspace · Sign in anytime to save privately"
    if is_guest
    else f"Welcome back, {user_name} · {user_role}"
)

render_html(f"""
<div style="text-align:center; padding: 22px 8px 6px 8px;">
    <div style="margin-bottom:14px;">
        <span style="
            display:inline-block;
            background:#111615;
            border:1px solid #242E2B;
            color:#94A3B8;
            font-size:11.5px;
            font-weight:600;
            padding:4px 13px;
            border-radius:999px;">
            {pill_banner}
        </span>
    </div>
    <h1 style="
        font-family:'Plus Jakarta Sans', sans-serif;
        color:#F8FAFC;
        font-size:clamp(34px, 6.5vw, 62px);
        font-weight:800;
        line-height:1.05;
        letter-spacing:-0.045em;
        max-width:860px;
        margin:0 auto 14px auto;">
        Read deeper. <span style="color:#10B981;">Every claim sourced.</span>
    </h1>
    <p style="
        color:#94A3B8;
        font-size:clamp(14.5px, 2.2vw, 17.5px);
        line-height:1.58;
        max-width:600px;
        margin:0 auto 10px auto;">
        How academic papers actually connect—checked page by page,
        turned into structured insights and research gaps you can act on today.
    </p>
    <div style="
        color:#64748B;
        font-size:12.5px;
        margin-bottom:18px;">
        {total_papers} indexed manuscripts · {total_quotes} page-verified quotes · {coverage_pct}% synthesized
    </div>
</div>
""")

cta1, cta2, cta3 = st.columns([1.3, 1.1, 1.3])
with cta2:
    b_left, b_right = st.columns(2, gap="small")
    with b_left:
        if st.button("Open Library", type="primary", use_container_width=True):
            st.switch_page("pages/1_Research_Library.py")
    with b_right:
        if st.button("Analyze Paper", use_container_width=True):
            st.switch_page("pages/2_Paper_Intelligence.py")

# Interactive Glitter Particle-Wave Canvas (click or hover to ripple!)
components.html(interactive_glitter_canvas_html(), height=135)

# Floating Obsidian Glass Proof Card
render_html(f"""
<div style="margin: -10px auto 38px auto;">
    {hero_scientific_visual()}
</div>
""")

st.markdown("---")


# ==================================================
# SECTION 2: PROVENANCE SYSTEM
# ==================================================

prov_left, prov_right = st.columns([1, 1.25], gap="large")

with prov_left:
    render_html("""
    <div style="padding-top:8px;">
        <h2 style="
            font-family:'Plus Jakarta Sans', sans-serif;
            color:#F8FAFC;
            font-size:clamp(26px, 4.5vw, 38px);
            font-weight:800;
            line-height:1.08;
            letter-spacing:-0.04em;
            margin:0 0 14px 0;">
            Most AI summaries<br>are never checked.
        </h2>
        <p style="
            color:#94A3B8;
            font-size:15px;
            line-height:1.65;
            margin:0;">
            Generic chatbots invent citations and blur study limitations.
            In ResearchLens AI, every extracted finding wears a provenance label
            with an exact PDF page anchor and verbatim quote.
        </p>
    </div>
    """)

with prov_right:
    provenance_rows = [
        (
            "Page-Verified",
            "emerald",
            "Extracted directly from page-indexed PDF text with exact page number and verbatim quote.",
        ),
        (
            "Cross-Corpus",
            "blue",
            "Corroborated across two or more manuscripts inside the Comparative Analysis matrix.",
        ),
        (
            "Author Claimed",
            "gold",
            "Stated by the original authors in the abstract or discussion without external replication.",
        ),
        (
            "Sources Differ",
            "rose",
            "Two papers in your library report conflicting empirical outcomes. We flag both.",
        ),
    ]

    for badge_txt, badge_color, explanation in provenance_rows:
        pill = status_badge(badge_txt, badge_color)
        render_html(f"""
        <div class="lv-row" style="
            padding:13px 16px;
            margin-bottom:10px;
            display:flex;
            align-items:flex-start;
            gap:14px;">
            <div style="min-width:116px; padding-top:2px;">
                {pill}
            </div>
            <div style="color:#CBD5E1; font-size:13.5px; line-height:1.55;">
                {html.escape(explanation)}
            </div>
        </div>
        """)

st.markdown("---")


# ==================================================
# SECTION 3: KEYNOTE-SCALE CORPUS TELEMETRY
# ==================================================

render_html(f"""
<div style="padding: 6px 0 12px 0;">
    <div style="
        font-family:'Plus Jakarta Sans', sans-serif;
        color:#F8FAFC;
        font-size:clamp(36px, 6.5vw, 64px);
        font-weight:800;
        letter-spacing:-0.05em;
        line-height:1.05;
        margin-bottom:10px;">
        {total_words:,} <span style="font-size:clamp(18px, 3vw, 28px); color:#10B981; font-weight:700; letter-spacing:-0.02em;">words indexed</span>
    </div>
    <p style="
        color:#94A3B8;
        font-size:15px;
        line-height:1.6;
        max-width:620px;
        margin:0 0 16px 0;">
        Across <strong style="color:#F8FAFC;">{total_papers} academic manuscripts</strong> ({total_pages} pages total),
        with <strong style="color:#10B981;">{coverage_pct}% synthesis coverage</strong> and
        <strong style="color:#C5A059;">{total_quotes} page-anchored quotes</strong> verified.
    </p>
</div>
""")

with st.container(border=True):
    chart_top_l, chart_top_r = st.columns([2, 1])
    with chart_top_l:
        render_html(f"""
        <div>
            <div style="color:#94A3B8; font-size:12.5px; font-weight:600;">Corpus depth &amp; rigor trajectory</div>
            <div style="display:flex; align-items:baseline; gap:12px; margin-top:4px;">
                <span style="font-size:28px; font-weight:800; color:#F8FAFC; letter-spacing:-0.03em;">
                    {total_pages} Pages
                </span>
                <span style="color:#10B981; font-size:12.5px; font-weight:700;">
                    ▲ {analysed_count}/{total_papers} verified
                </span>
            </div>
        </div>
        """)
    with chart_top_r:
        render_html(f"""
        <div style="text-align:right; padding-top:6px;">
            {status_badge("Live Workspace", "emerald")}
        </div>
        """)

    if papers:
        titles = [
            (p.get("title") or p.get("name", "Untitled"))[:28]
            + ("..." if len(p.get("title") or p.get("name", "")) > 28 else "")
            for p in papers
        ]
        page_counts = [int(p.get("page_count", 0) or 0) for p in papers]

        fig = go.Figure(
            data=[
                go.Scatter(
                    x=titles,
                    y=page_counts,
                    mode="lines+markers",
                    fill="tozeroy",
                    fillcolor="rgba(16, 185, 129, 0.12)",
                    line=dict(color="#10B981", width=2.8),
                    marker=dict(
                        size=9,
                        color=["#10B981" if p.get("id") in analyses else "#C5A059" for p in papers],
                        line=dict(color="#050505", width=2),
                    ),
                    hovertemplate="<b>%{x}</b><br>Length: %{y} pages<extra></extra>",
                )
            ]
        )
        fig.update_layout(
            height=240,
            margin=dict(l=12, r=12, t=16, b=40),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            hovermode="x unified",
            font=dict(color="#94A3B8", family="Plus Jakarta Sans", size=12),
            xaxis=dict(
                showgrid=False,
                zeroline=False,
                showspikes=True,
                spikecolor="#334155",
                spikethickness=1,
            ),
            yaxis=dict(
                gridcolor="rgba(148, 163, 184, 0.10)",
                zeroline=False,
            ),
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        empty_state(
            title="Upload PDFs to Populate Your Corpus Trajectory",
            description="Your page volume, rigor scores, and page-grounded citations appear here automatically.",
        )

st.markdown("---")


# ==================================================
# SECTION 4: INTERACTIVE WORKFLOW SWITCHER
# ==================================================

render_html("""
<div style="margin-bottom:20px;">
    <h2 style="
        font-family:'Plus Jakarta Sans', sans-serif;
        color:#F8FAFC;
        font-size:clamp(26px, 4.5vw, 38px);
        font-weight:800;
        letter-spacing:-0.04em;
        line-height:1.08;
        margin:0;">
        Ingest it. Interrogate. Compare. Discover.
    </h2>
</div>
""")

if "active_workflow_step" not in st.session_state:
    st.session_state.active_workflow_step = 0

step_defs = [
    (
        "Step 1 · Research Library",
        "Upload & page-index your PDFs",
        "Every paragraph is extracted cleanly and anchored to its exact source page number.",
        "pages/1_Research_Library.py",
        "Open Research Library",
    ),
    (
        "Step 2 · Paper Intelligence",
        "Deconstruct methodology & verbatim quotes",
        "Extract research questions, experimental design, limitations, and page-cited proof.",
        "pages/2_Paper_Intelligence.py",
        "Open Paper Intelligence",
    ),
    (
        "Step 3 · Comparative Analysis",
        "Benchmark multiple studies side-by-side",
        "Compare rigor scores, theoretical frameworks, and empirical consensus in one matrix.",
        "pages/3_Comparative_Analysis.py",
        "Open Comparative Analysis",
    ),
    (
        "Step 4 · Research Gap Explorer",
        "Map underexplored frontiers & contradictions",
        "Spot recurring blind spots across your corpus and generate actionable next-study proposals.",
        "pages/4_Research_Gap_Explorer.py",
        "Open Gap Explorer",
    ),
]

wf_left, wf_right = st.columns([1.15, 1.1], gap="large")

with wf_left:
    for idx, (tag, headline, desc, _, _) in enumerate(step_defs):
        is_selected = st.session_state.active_workflow_step == idx
        border_col = "#10B981" if is_selected else "#1B2220"
        bg_col = "#111715" if is_selected else "#0A0D0C"
        render_html(f"""
        <div style="
            background:{bg_col};
            border:1px solid {border_col};
            border-radius:14px;
            padding:15px 18px;
            margin-bottom:10px;">
            <div style="font-family:'JetBrains Mono', monospace; color:#10B981; font-size:11px; font-weight:600; margin-bottom:4px;">
                {html.escape(tag)}
            </div>
            <div style="color:#F8FAFC; font-size:16.5px; font-weight:700; letter-spacing:-0.02em;">
                {html.escape(headline)}
            </div>
            <div style="color:#94A3B8; font-size:13.5px; line-height:1.55; margin-top:4px;">
                {html.escape(desc)}
            </div>
        </div>
        """)

    s_cols = st.columns(4, gap="small")
    for idx, col in enumerate(s_cols):
        with col:
            if st.button(
                f"Step {idx + 1}",
                key=f"wf_btn_{idx}",
                type="primary" if st.session_state.active_workflow_step == idx else "secondary",
                use_container_width=True,
            ):
                st.session_state.active_workflow_step = idx
                st.rerun()

with wf_right:
    active_idx = st.session_state.active_workflow_step
    sel_tag, sel_head, sel_desc, sel_page, sel_cta = step_defs[active_idx]

    with st.container(border=True):
        render_html(f"""
        <div style="padding:8px 4px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
                {status_badge(sel_tag, "emerald")}
                <span style="font-family:'JetBrains Mono', monospace; color:#64748B; font-size:11px;">
                    MODULE 0{active_idx + 1} / 04
                </span>
            </div>
            <div style="
                color:#F8FAFC;
                font-size:22px;
                font-weight:800;
                letter-spacing:-0.03em;
                line-height:1.2;
                margin-bottom:10px;">
                {html.escape(sel_head)}
            </div>
            <p style="color:#94A3B8; font-size:14px; line-height:1.65; margin-bottom:18px;">
                {html.escape(sel_desc)}
            </p>
            <div style="
                background:#070A09;
                border:1px solid #1E2624;
                border-radius:12px;
                padding:14px;
                margin-bottom:16px;">
                <div style="font-family:'JetBrains Mono', monospace; color:#84A98C; font-size:10.5px; margin-bottom:8px;">
                    LIVE WORKSPACE READINESS
                </div>
                <div style="display:flex; justify-content:space-between; color:#E2E8F0; font-size:13.5px; margin-bottom:6px;">
                    <span>Indexed Papers</span>
                    <strong>{total_papers}</strong>
                </div>
                <div style="display:flex; justify-content:space-between; color:#E2E8F0; font-size:13.5px; margin-bottom:6px;">
                    <span>Synthesized Dossiers</span>
                    <strong style="color:#10B981;">{analysed_count}</strong>
                </div>
                <div style="display:flex; justify-content:space-between; color:#E2E8F0; font-size:13.5px;">
                    <span>Cross-Study Reports</span>
                    <strong style="color:#C5A059;">{len(comparisons)}</strong>
                </div>
            </div>
        </div>
        """)
        if st.button(sel_cta, type="primary", key="launch_active_step", use_container_width=True):
            st.switch_page(sel_page)


# ==================================================
# SECTION 5: LITERATURE WATCHLIST LEDGER
# ==================================================

if papers:
    st.markdown("---")
    render_html("""
    <div style="margin-bottom:16px;">
        <h2 style="
            font-family:'Plus Jakarta Sans', sans-serif;
            color:#F8FAFC;
            font-size:clamp(24px, 4vw, 32px);
            font-weight:800;
            letter-spacing:-0.035em;
            margin:0 0 6px 0;">
            Literature Watchlist. Track every paper.
        </h2>
        <p style="color:#94A3B8; font-size:14.5px; margin:0;">
            Rigor scores and page-grounded evidence counts extracted directly from your uploaded PDFs.
        </p>
    </div>
    """)

    for paper in papers[-6:][::-1]:
        pid = paper.get("id", "")
        safe_title = html.escape(str(paper.get("title") or paper.get("name", "Untitled")))
        safe_authors = html.escape(str(paper.get("authors", "Unspecified Authors")))
        p_pages = int(paper.get("page_count", 0) or 0)
        analysis = analyses.get(pid)

        if analysis:
            rigor = analysis.get("rigor_scores", {})
            avg_rigor = round(sum(int(v) for v in rigor.values()) / max(len(rigor), 1)) if rigor else 80
            q_count = len(analysis.get("page_evidence", []))
            metric_html = f"""
            <div style="text-align:right;">
                <div style="color:#F8FAFC; font-size:14.5px; font-weight:700;">{avg_rigor}/100 Rigor</div>
                <div style="color:#10B981; font-size:11.5px; font-weight:600;">+{q_count} verified quotes</div>
            </div>
            """
            badge = status_badge("Page-Verified", "emerald")
        else:
            metric_html = f"""
            <div style="text-align:right;">
                <div style="color:#F8FAFC; font-size:14.5px; font-weight:700;">{p_pages} pages</div>
                <div style="color:#C5A059; font-size:11.5px; font-weight:600;">Awaiting synthesis</div>
            </div>
            """
            badge = status_badge("Indexed", "gold")

        render_html(f"""
        <div class="lv-row" style="
            padding:14px 16px;
            margin-bottom:10px;
            display:flex;
            align-items:center;
            justify-content:space-between;
            flex-wrap:wrap;
            gap:12px;">
            <div style="min-width:180px; flex:1;">
                <div style="
                    color:#F8FAFC;
                    font-size:15px;
                    font-weight:700;
                    white-space:nowrap;
                    overflow:hidden;
                    text-overflow:ellipsis;">
                    {safe_title}
                </div>
                <div style="color:#64748B; font-size:12px; margin-top:2px;">
                    {safe_authors}
                </div>
            </div>
            <div style="display:flex; align-items:center; gap:14px; flex-shrink:0;">
                {metric_html}
                {badge}
            </div>
        </div>
        """)