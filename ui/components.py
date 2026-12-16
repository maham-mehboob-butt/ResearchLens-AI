import html
import os
import streamlit as st
from ui.assets import get_icon
from services.auth import get_current_user, logout_user
from services.storage import reset_workspace_data


def render_html(markup: str) -> None:
    """Safely renders multi-line HTML blocks without Markdown indentation artifacts."""
    cleaned = "\n".join(line.strip() for line in markup.strip().splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def render_sidebar() -> None:
    """
    Renders LaunchVault's signature floating top glass navigation pill bar
    across every page, including researcher profile status, Workspace Reset, and Sign Out.
    """
    papers = st.session_state.get("research_papers", [])
    user = get_current_user()
    api_configured = bool(os.getenv("GEMINI_API_KEY", "").strip())
    dot_color = "#10B981" if api_configured else "#C5A059"
    logo_svg = get_icon("logo", size=22)

    with st.container(border=True):
        c_brand, c_nav1, c_nav2, c_nav3, c_nav4, c_nav5, c_reset, c_auth = st.columns(
            [1.45, 0.85, 0.85, 1.0, 0.9, 1.05, 0.95, 0.95],
            vertical_alignment="center",
        )
        with c_brand:
            user_tag = html.escape(user.get("name", "Workspace")) if user else "ResearchLens"
            render_html(f"""
            <div style="display:flex; align-items:center; gap:9px;">
                {logo_svg}
                <div>
                    <div style="
                        font-family:'Plus Jakarta Sans', sans-serif;
                        font-size:16px;
                        font-weight:800;
                        color:#F8FAFC;
                        line-height:1.1;
                        letter-spacing:-0.03em;">
                        ResearchLens
                    </div>
                    <div style="
                        font-family:'JetBrains Mono', monospace;
                        font-size:10px;
                        color:#10B981;">
                        ● {user_tag} ({len(papers)} PDFs)
                    </div>
                </div>
            </div>
            """)
        with c_nav1:
            st.page_link("app.py", label="Overview")
        with c_nav2:
            st.page_link("pages/1_Research_Library.py", label="Library")
        with c_nav3:
            st.page_link("pages/2_Paper_Intelligence.py", label="Intelligence")
        with c_nav4:
            st.page_link("pages/3_Comparative_Analysis.py", label="Compare")
        with c_nav5:
            st.page_link("pages/4_Research_Gap_Explorer.py", label="Gap Explorer")
        with c_reset:
            if st.button("Reset", key="top_reset_ws", help="Clear current PDFs & start fresh", use_container_width=True):
                reset_workspace_data()
                st.rerun()
        with c_auth:
            if user:
                if st.button("Sign out", key="top_sign_out", use_container_width=True):
                    logout_user()
                    st.rerun()
            else:
                render_html(f"""
                <div style="text-align:right; font-family:'JetBrains Mono', monospace; font-size:11px; color:#94A3B8;">
                    <span style="color:{dot_color};">●</span> Ready
                </div>
                """)


def page_header(
    eyebrow: str,
    title: str,
    description: str,
    banner_variant: str | None = None,
) -> None:
    """Renders a bold, tight-tracked LaunchVault-style page header."""
    safe_eyebrow = html.escape(eyebrow.upper())
    safe_title = html.escape(title)
    safe_desc = html.escape(description)

    render_html(f"""
    <div style="padding: 18px 0 22px 0;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#10B981;
            font-size:11px;
            letter-spacing:1.8px;
            font-weight:600;
            margin-bottom:10px;">
            {safe_eyebrow}
        </div>
        <h1 style="
            font-family:'Plus Jakarta Sans', sans-serif;
            color:#F8FAFC;
            font-size:46px;
            font-weight:800;
            line-height:1.06;
            letter-spacing:-0.04em;
            margin:0 0 12px 0;">
            {safe_title}
        </h1>
        <p style="
            color:#94A3B8;
            font-size:16px;
            line-height:1.6;
            max-width:680px;
            margin:0;">
            {safe_desc}
        </p>
    </div>
    """)


def section_header(index: str, title: str, subtitle: str = "") -> None:
    """Renders a clean editorial section header with tight display typography."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    sub_html = (
        f'<p style="color:#94A3B8; font-size:15px; margin:6px 0 0 0; line-height:1.55;">{safe_sub}</p>'
        if safe_sub
        else ""
    )

    render_html(f"""
    <div style="margin: 34px 0 18px 0;">
        <h2 style="
            font-family:'Plus Jakarta Sans', sans-serif;
            color:#F8FAFC;
            font-size:32px;
            font-weight:800;
            letter-spacing:-0.035em;
            line-height:1.12;
            margin:0;">
            {safe_title}
        </h2>
        {sub_html}
    </div>
    """)


def metric_card(label: str, value: str, caption: str, accent: str = "#10B981") -> None:
    """Renders a sleek obsidian metric card with bold keynote numbers."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    safe_caption = html.escape(caption)

    render_html(f"""
    <div class="lv-card" style="padding:20px 22px;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#64748B;
            font-size:10.5px;
            letter-spacing:1.4px;
            font-weight:600;
            margin-bottom:8px;">
            {safe_label}
        </div>
        <div style="
            font-family:'Plus Jakarta Sans', sans-serif;
            color:#F8FAFC;
            font-size:36px;
            font-weight:800;
            letter-spacing:-0.04em;
            line-height:1.05;
            margin-bottom:6px;">
            {safe_value}
        </div>
        <div style="color:#94A3B8; font-size:12.5px;">
            {safe_caption}
        </div>
    </div>
    """)


def status_badge(label: str, variant: str = "emerald") -> str:
    """Returns GitHub/LaunchVault-style colored provenance pill badge."""
    palette = {
        "emerald": ("rgba(16, 185, 129, 0.14)", "#10B981", "rgba(16, 185, 129, 0.35)"),
        "gold": ("rgba(197, 160, 89, 0.14)", "#C5A059", "rgba(197, 160, 89, 0.35)"),
        "blue": ("rgba(56, 189, 248, 0.14)", "#38BDF8", "rgba(56, 189, 248, 0.35)"),
        "rose": ("rgba(244, 63, 94, 0.14)", "#FB7185", "rgba(244, 63, 94, 0.35)"),
        "muted": ("rgba(148, 163, 184, 0.10)", "#94A3B8", "rgba(148, 163, 184, 0.25)"),
    }
    bg, fg, border = palette.get(variant, palette["muted"])
    safe_label = html.escape(label)

    return f"""
    <span style="
        display:inline-flex;
        align-items:center;
        gap:6px;
        background:{bg};
        color:{fg};
        border:1px solid {border};
        border-radius:999px;
        padding:3px 11px;
        font-family:'Plus Jakarta Sans', sans-serif;
        font-size:11.5px;
        font-weight:700;
        white-space:nowrap;">
        {safe_label}
    </span>
    """


def empty_state(title: str, description: str, icon_name: str = "library") -> None:
    """Renders a clean obsidian empty state panel."""
    safe_title = html.escape(title)
    safe_desc = html.escape(description)
    icon_svg = get_icon(icon_name, color="#10B981", size=24)

    render_html(f"""
    <div class="lv-card" style="
        border-style:dashed;
        padding:36px 24px;
        text-align:center;
        margin:12px 0 20px 0;">
        <div style="
            display:inline-flex;
            align-items:center;
            justify-content:center;
            width:46px;
            height:46px;
            border-radius:12px;
            background:#121816;
            border:1px solid #1E2624;
            margin-bottom:14px;">
            {icon_svg}
        </div>
        <div style="
            color:#F8FAFC;
            font-size:20px;
            font-weight:700;
            letter-spacing:-0.02em;
            margin-bottom:6px;">
            {safe_title}
        </div>
        <div style="
            color:#94A3B8;
            font-size:14px;
            max-width:440px;
            margin:0 auto;
            line-height:1.6;">
            {safe_desc}
        </div>
    </div>
    """)