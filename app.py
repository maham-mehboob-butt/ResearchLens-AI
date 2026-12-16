"""
ResearchLens AI — Command Center & Authentication Gate.
AI-powered academic learning and research intelligence workspace for university students.
"""

import html
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go

from ui.theme import apply_theme
from ui.assets import get_icon, interactive_glitter_canvas_html, PAGE_FAVICON_SVG
from ui.components import (
    render_sidebar,
    section_header,
    metric_card,
    status_badge,
    empty_state,
    render_html,
)
from services.storage import init_workspace_state
from services.auth import (
    get_current_user,
    set_current_user,
    authenticate_user,
    register_user,
    sign_in_guest,
)


# ==================================================
# PAGE CONFIGURATION & THEME
# ==================================================

st.set_page_config(
    page_title="ResearchLens AI | Academic Learning & Research Intelligence",
    page_icon=PAGE_FAVICON_SVG,
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_theme()


# ==================================================
# AUTHENTICATION GATE (SIGN IN / REGISTER / GUEST)
# ==================================================

current_user = get_current_user()

if not current_user:
    logo_svg = get_icon("logo", size=28)
    render_html(f"""
    <div style="text-align:center; padding: 28px 0 10px 0;">
        <div style="display:inline-flex; align-items:center; gap:10px; margin-bottom:18px;">
            {logo_svg}
            <span style="
                font-family:'Plus Jakarta Sans', sans-serif;
                font-size:21px;
                font-weight:800;
                color:#F8FAFC;
                letter-spacing:-0.03em;">
                ResearchLens AI
            </span>
        </div>
        <h1 style="
            font-family:'Plus Jakarta Sans', sans-serif;
            font-size:clamp(32px, 6vw, 54px);
            font-weight:800;
            color:#F8FAFC;
            line-height:1.08;
            letter-spacing:-0.04em;
            margin:0 auto 14px auto;
            max-width:780px;">
            From Reading Research to <span style="color:#10B981;">Understanding Research.</span>
        </h1>
        <p style="
            color:#94A3B8;
            font-size:15.5px;
            max-width:600px;
            margin:0 auto 10px auto;
            line-height:1.6;">
            An AI-powered academic learning and research intelligence workspace that helps students understand complex scholarly papers, compare findings, explore academic concepts and develop stronger research questions.
        </p>
    </div>
    """)

    components.html(interactive_glitter_canvas_html(), height=135)

    _, auth_col, _ = st.columns([1.05, 1.3, 1.05])
    with auth_col:
        with st.container(border=True):
            default_tab = st.session_state.pop("auth_default_tab", "signin")
            if default_tab == "register":
                tab_signup, tab_login = st.tabs(["Create Free Account", "Sign In"])
            else:
                tab_login, tab_signup = st.tabs(["Sign In", "Create Free Account"])

            with tab_login:
                with st.form("login_form", clear_on_submit=False):
                    email_in = st.text_input("Academic or Personal Email", placeholder="student@university.edu")
                    pass_in = st.text_input("Password", type="password", placeholder="••••••••")
                    submitted_login = st.form_submit_button(
                        "Sign In to Workspace", type="primary", use_container_width=True
                    )
                    if submitted_login:
                        ok, msg, profile = authenticate_user(email_in, pass_in)
                        if ok and profile:
                            set_current_user(profile)
                            st.rerun()
                        else:
                            st.error(msg)

            with tab_signup:
                with st.form("signup_form", clear_on_submit=False):
                    name_up = st.text_input("Full Name", placeholder="Ada Lovelace")
                    email_up = st.text_input("University or Personal Email", placeholder="ada@oxford.ac.uk")
                    pass_up = st.text_input("Create Password (min. 6 chars)", type="password", placeholder="••••••••")
                    submitted_signup = st.form_submit_button(
                        "Create Student Workspace", type="primary", use_container_width=True
                    )
                    if submitted_signup:
                        ok, msg, profile = register_user(name_up, email_up, pass_up)
                        if ok and profile:
                            set_current_user(profile)
                            st.rerun()
                        else:
                            st.error(msg)

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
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

total_papers = len(papers)
analyzed_count = sum(1 for p in papers if p.get("id") in analyses)
pending_count = max(total_papers - analyzed_count, 0)
total_pages = sum(int(p.get("page_count", 0) or 0) for p in papers)
total_words = sum(int(p.get("word_count", 0) or 0) for p in papers)

is_guest = current_user.get("user_id") == "default_workspace"
safe_user_name = html.escape(current_user.get("name", "Student Researcher"))
safe_user_role = html.escape(current_user.get("role", "Academic Learning Workspace"))


# ==================================================
# 1. CENTERED KEYNOTE HERO SECTION
# ==================================================

status_pill_text = (
    "AI-Powered Academic Learning & Research Intelligence · Guest Workspace"
    if is_guest
    else f"Welcome back, {safe_user_name} · {safe_user_role}"
)

render_html(f"""
<div style="text-align:center; padding: 34px 12px 6px 12px;">
    <div style="
        display:inline-flex;
        align-items:center;
        gap:8px;
        background:#0E1412;
        border:1px solid #1E2825;
        border-radius:999px;
        padding:6px 16px;
        margin-bottom:20px;">
        <span style="width:7px; height:7px; border-radius:50%; background:#10B981;"></span>
        <span style="color:#CBD5E1; font-size:12.5px; font-weight:600;">
            {status_pill_text}
        </span>
    </div>

    <h1 style="
        font-family:'Plus Jakarta Sans', sans-serif;
        color:#F8FAFC;
        font-size:clamp(32px, 6.2vw, 58px);
        font-weight:800;
        line-height:1.06;
        letter-spacing:-0.04em;
        max-width:860px;
        margin:0 auto 18px auto;">
        From Reading Research to <span style="color:#10B981;">Understanding Research.</span>
    </h1>

    <p style="
        color:#94A3B8;
        font-size:16px;
        line-height:1.65;
        max-width:680px;
        margin:0 auto 18px auto;">
        An AI-powered academic learning and research intelligence workspace that helps students
        understand complex scholarly papers, compare findings, explore academic concepts and
        develop stronger research questions.
    </p>
</div>
""")

# Primary & Secondary Pill CTAs
_, cta1, cta2, _ = st.columns([1.25, 1.15, 1.15, 1.25], gap="small")
with cta1:
    if st.button("Upload Publications →", type="primary", use_container_width=True):
        st.switch_page("pages/1_Research_Library.py")
with cta2:
    if st.button("Explore Paper Intelligence", use_container_width=True):
        st.switch_page("pages/2_Paper_Intelligence.py")

# Subtle Interactive Particle Wave
components.html(interactive_glitter_canvas_html(), height=130)


# ==================================================
# 2. THE STUDENT CHALLENGE & LEARNING SOLUTION
# ==================================================

prob_col, sol_col = st.columns(2, gap="large")

with prob_col:
    render_html("""
    <div class="lv-card" style="padding:22px 24px; height:100%; border-left:3px solid #C5A059;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#C5A059;
            font-size:10.5px;
            letter-spacing:1.6px;
            font-weight:600;
            margin-bottom:8px;">
            THE LEARNING CHALLENGE
        </div>
        <div style="
            color:#F8FAFC;
            font-size:19px;
            font-weight:700;
            letter-spacing:-0.02em;
            margin-bottom:10px;">
            Why Scholarly Literature Feels Overwhelming
        </div>
        <p style="
            color:#94A3B8;
            font-size:14.5px;
            line-height:1.65;
            margin:0;">
            Academic research can be overwhelming. Students often struggle with complex terminology,
            disconnected findings, methodological differences and identifying meaningful research questions.
        </p>
    </div>
    """)

with sol_col:
    render_html("""
    <div class="lv-card" style="padding:22px 24px; height:100%; border-left:3px solid #10B981;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#10B981;
            font-size:10.5px;
            letter-spacing:1.6px;
            font-weight:600;
            margin-bottom:8px;">
            THE RESEARCHLENS SOLUTION
        </div>
        <div style="
            color:#F8FAFC;
            font-size:19px;
            font-weight:700;
            letter-spacing:-0.02em;
            margin-bottom:10px;">
            Interactive, Evidence-Grounded Learning
        </div>
        <p style="
            color:#94A3B8;
            font-size:14.5px;
            line-height:1.65;
            margin:0;">
            ResearchLens AI transforms academic publications into an interactive learning environment
            where students can explore individual papers, ask evidence-based questions, compare studies
            and investigate potential research opportunities.
        </p>
    </div>
    """)


# ==================================================
# 3. FOUR CORE LEARNING & RESEARCH MODULES
# ==================================================

section_header(
    "01",
    "Four Core Modules",
    "A structured academic workflow guiding students from initial reading to original inquiry.",
)

modules = [
    (
        "01",
        "Research Library",
        "Organize and explore academic publications.",
        "library",
        "pages/1_Research_Library.py",
        "Open Library →",
    ),
    (
        "02",
        "Paper Intelligence",
        "Understand research questions, methodologies, findings and limitations.",
        "intelligence",
        "pages/2_Paper_Intelligence.py",
        "Open Intelligence →",
    ),
    (
        "03",
        "Comparative Analysis",
        "Discover relationships, similarities and differences across studies.",
        "compare",
        "pages/3_Comparative_Analysis.py",
        "Compare Studies →",
    ),
    (
        "04",
        "Research Gap Explorer",
        "Explore potential research opportunities and develop research questions.",
        "gaps",
        "pages/4_Research_Gap_Explorer.py",
        "Explore Gaps →",
    ),
]

mod_cols = st.columns(4, gap="medium")
for idx, (num, m_title, m_desc, icon_key, page_path, btn_label) in enumerate(modules):
    icon_svg = get_icon(icon_key, color="#10B981", size=18)
    with mod_cols[idx]:
        render_html(f"""
        <div class="lv-card" style="padding:20px; margin-bottom:10px; min-height:185px; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
                <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:14px;">
                    <span style="
                        font-family:'JetBrains Mono', monospace;
                        color:#10B981;
                        font-size:11px;
                        font-weight:600;
                        letter-spacing:1.2px;">
                        MODULE {num}
                    </span>
                    <div style="
                        display:inline-flex;
                        align-items:center;
                        justify-content:center;
                        width:32px;
                        height:32px;
                        border-radius:8px;
                        background:#121816;
                        border:1px solid #1E2624;">
                        {icon_svg}
                    </div>
                </div>
                <div style="
                    color:#F8FAFC;
                    font-size:17px;
                    font-weight:700;
                    letter-spacing:-0.02em;
                    margin-bottom:8px;">
                    {html.escape(m_title)}
                </div>
                <div style="
                    color:#94A3B8;
                    font-size:13.5px;
                    line-height:1.55;">
                    {html.escape(m_desc)}
                </div>
            </div>
        </div>
        """)
        if st.button(btn_label, key=f"mod_nav_{num}", use_container_width=True):
            st.switch_page(page_path)


# ==================================================
# 4. LIVE WORKSPACE TELEMETRY
# ==================================================

section_header(
    "02",
    "Workspace Telemetry",
    "Real-time progress across your indexed academic publications and synthesized study guides.",
)

m1, m2, m3, m4 = st.columns(4, gap="medium")
with m1:
    metric_card("INDEXED PAPERS", f"{total_papers}", "Active study library")
with m2:
    metric_card("DEEP SYNTHESES", f"{analyzed_count}", f"{pending_count} awaiting extraction")
with m3:
    metric_card("INDEXED PAGES", f"{total_pages:,}", f"{total_words:,} searchable words")
with m4:
    coverage = int((analyzed_count / total_papers) * 100) if total_papers > 0 else 0
    metric_card("SYNTHESIS COVERAGE", f"{coverage}%", "Page-grounded insights")


# ==================================================
# 5. EVIDENCE PROVENANCE & CORPUS DEPTH
# ==================================================

section_header(
    "03",
    "Verification That Builds Academic Rigor",
    "Every extracted insight is classified by source provenance so students learn to verify claims.",
)

prov_left, prov_right = st.columns([1.15, 1.25], gap="large")

with prov_left:
    provenance_levels = [
        ("Page-Verified", "emerald", "Claim anchored to an exact PDF page number and verbatim quote."),
        ("Cross-Corpus", "blue", "Consensus pattern confirmed across multiple uploaded studies."),
        ("Author Claimed", "gold", "Stated in manuscript prose without external empirical replication."),
        ("Sources Differ", "rose", "Conflicting empirical outcomes detected across compared papers."),
    ]
    for badge_text, variant, desc in provenance_levels:
        pill = status_badge(badge_text, variant)
        render_html(f"""
        <div class="lv-row" style="
            display:flex;
            align-items:center;
            justify-content:space-between;
            gap:16px;
            padding:14px 18px;
            margin-bottom:10px;">
            <div style="flex-shrink:0; min-width:128px;">{pill}</div>
            <div style="color:#94A3B8; font-size:13.5px; line-height:1.5;">
                {html.escape(desc)}
            </div>
        </div>
        """)

with prov_right:
    with st.container(border=True):
        if papers:
            labels = [
                (p.get("title") or p.get("name", f"Paper {i + 1}"))[:22] + ("…" if len(p.get("title") or p.get("name", "")) > 22 else "")
                for i, p in enumerate(papers)
            ]
            counts = [int(p.get("page_count", 0) or 0) for p in papers]
            colors = [
                "#10B981" if p.get("id") in analyses else "#2A3935"
                for p in papers
            ]

            fig = go.Figure(
                data=[
                    go.Bar(
                        x=labels,
                        y=counts,
                        marker=dict(color=colors, line=dict(width=0), cornerradius=6),
                        text=[f"{c}p" for c in counts],
                        textposition="outside",
                        textfont=dict(color="#94A3B8", size=11, family="JetBrains Mono"),
                        hovertemplate="<b>%{x}</b><br>Pages: %{y}<extra></extra>",
                    )
                ]
            )
            fig.update_layout(
                title=dict(
                    text="Corpus Page Depth & Synthesis Status",
                    font=dict(color="#F8FAFC", size=14, family="Plus Jakarta Sans"),
                    x=0.02,
                ),
                height=265,
                margin=dict(l=16, r=16, t=42, b=28),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(
                    showgrid=False,
                    tickfont=dict(color="#94A3B8", size=11),
                    linecolor="#1E2624",
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="#18201E",
                    tickfont=dict(color="#64748B", size=10.5),
                    zeroline=False,
                ),
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            render_html("""
            <div style="padding:26px 20px; text-align:center;">
                <div style="
                    display:flex;
                    justify-content:space-between;
                    align-items:center;
                    border-bottom:1px solid #1E2624;
                    padding-bottom:12px;
                    margin-bottom:20px;">
                    <span style="color:#F8FAFC; font-weight:700; font-size:14px;">Study Corpus Overview</span>
                    <span style="color:#10B981; font-size:12px; font-weight:700;">Ready for PDFs</span>
                </div>
                <div style="
                    color:#F8FAFC;
                    font-size:38px;
                    font-weight:800;
                    letter-spacing:-0.04em;
                    margin-bottom:6px;">
                    0 <span style="color:#10B981; font-size:20px;">Indexed</span>
                </div>
                <p style="color:#64748B; font-size:13px; margin:0;">
                    Upload scholarly PDFs in the Research Library to visualize page depth and synthesis progress.
                </p>
            </div>
            """)


# ==================================================
# 6. RECENT PUBLICATIONS LEDGER
# ==================================================

section_header(
    "04",
    "Recent Publications",
    "Recently added papers in your workspace and their current synthesis status.",
)

if not papers:
    empty_state(
        title="No Publications Indexed Yet",
        description="Upload academic PDFs in the Research Library to start exploring concepts, methodologies, and research questions.",
        icon_name="library",
    )
    _, btn_c, _ = st.columns([1.4, 1, 1.4])
    with btn_c:
        if st.button("Open Research Library", type="primary", use_container_width=True):
            st.switch_page("pages/1_Research_Library.py")
else:
    recent_papers = list(reversed(papers[-6:]))
    for paper in recent_papers:
        pid = paper.get("id", "")
        safe_title = html.escape(str(paper.get("title") or paper.get("name", "Untitled Paper")))
        safe_authors = html.escape(str(paper.get("authors", "Unspecified Authors")))
        p_pages = int(paper.get("page_count", 0) or 0)
        p_words = int(paper.get("word_count", 0) or 0)
        is_analyzed = pid in analyses

        badge_markup = (
            status_badge("Synthesized", "emerald")
            if is_analyzed
            else status_badge("Awaiting Synthesis", "gold")
        )

        col_info, col_act = st.columns([4.2, 1], vertical_alignment="center")
        with col_info:
            render_html(f"""
            <div class="lv-row" style="
                display:flex;
                align-items:center;
                justify-content:space-between;
                gap:16px;
                padding:14px 18px;
                flex-wrap:wrap;">
                <div>
                    <div style="
                        color:#F8FAFC;
                        font-size:15px;
                        font-weight:700;
                        letter-spacing:-0.01em;">
                        {safe_title}
                    </div>
                    <div style="
                        font-family:'JetBrains Mono', monospace;
                        color:#64748B;
                        font-size:11px;
                        margin-top:4px;">
                        {safe_authors} · {p_pages} PAGES · {p_words:,} WORDS
                    </div>
                </div>
                <div>{badge_markup}</div>
            </div>
            """)
        with col_act:
            if st.button(
                "Inspect →" if is_analyzed else "Analyze →",
                key=f"home_open_{pid}",
                type="primary" if not is_analyzed else "secondary",
                use_container_width=True,
            ):
                st.session_state["selected_paper_id"] = pid
                st.switch_page("pages/2_Paper_Intelligence.py")