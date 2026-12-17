import html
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
    Renders a responsive floating glass top navigation bar:
    - Desktop (> 768px): Brand + 5 inline links + Reset + Sign in & Register (for Guests) or Sign out (for Users)
    - Mobile (<= 768px): Compact single-row Brand + '☰ Menu' popover + Sign in / Register
    """
    papers = st.session_state.get("research_papers", [])
    user = get_current_user()
    is_guest = not user or user.get("user_id") == "default_workspace"
    logo_svg = get_icon("logo", size=20)

    with st.container(border=True):
        if is_guest:
            c_brand, c_ov, c_lib, c_int, c_cmp, c_gap, c_reset, c_mob_menu, c_signin, c_reg = st.columns(
                [1.55, 0.78, 0.72, 0.88, 0.78, 0.68, 0.68, 0.05, 0.78, 0.82],
                vertical_alignment="center",
            )
        else:
            c_brand, c_ov, c_lib, c_int, c_cmp, c_gap, c_reset, c_mob_menu, c_signout = st.columns(
                [1.65, 0.82, 0.76, 0.92, 0.82, 0.72, 0.72, 0.05, 0.92],
                vertical_alignment="center",
            )

        with c_brand:
            user_tag = "Guest" if is_guest else html.escape(user.get("name", "Researcher"))
            full_name = "Guest Researcher" if is_guest else str(user.get("name") or "Researcher")
            initials = "".join(part[0].upper() for part in full_name.split()[:2]) or "GR"
            avatar_bg = "#1E2624" if is_guest else "rgba(16, 185, 129, 0.20)"
            avatar_border = "#2D3D38" if is_guest else "#10B981"
            avatar_fg = "#94A3B8" if is_guest else "#10B981"
            render_html(f"""
            <div style="display:flex; align-items:center; gap:9px;">
                {logo_svg}
                <div>
                    <div style="
                        font-family:'Plus Jakarta Sans', sans-serif;
                        font-size:15px;
                        font-weight:800;
                        color:#F8FAFC;
                        line-height:1.1;
                        letter-spacing:-0.03em;
                        white-space:nowrap;">
                        ResearchLens <span style="color:#10B981;">AI</span>
                    </div>
                    <div style="
                        display:flex;
                        align-items:center;
                        gap:5px;
                        font-family:'JetBrains Mono', monospace;
                        font-size:9.5px;
                        color:#10B981;
                        margin-top:2px;
                        white-space:nowrap;">
                        <span style="
                            display:inline-flex;
                            align-items:center;
                            justify-content:center;
                            width:15px;
                            height:15px;
                            border-radius:999px;
                            background:{avatar_bg};
                            border:1px solid {avatar_border};
                            color:{avatar_fg};
                            font-size:8px;
                            font-weight:700;">
                            {html.escape(initials)}
                        </span>
                        {user_tag} ({len(papers)})
                    </div>
                </div>
            </div>
            """)

        # Desktop direct navigation links
        with c_ov:
            st.page_link("app.py", label="Overview", use_container_width=True)
        with c_lib:
            st.page_link("pages/1_Research_Library.py", label="Library", use_container_width=True)
        with c_int:
            st.page_link("pages/2_Paper_Intelligence.py", label="Intelligence", use_container_width=True)
        with c_cmp:
            st.page_link("pages/3_Comparative_Analysis.py", label="Compare", use_container_width=True)
        with c_gap:
            st.page_link("pages/4_Research_Gap_Explorer.py", label="Gaps", use_container_width=True)

        # Desktop Reset button
        with c_reset:
            if st.button("Reset", key="desk_reset_ws", use_container_width=True):
                reset_workspace_data()
                st.rerun()

        # Mobile-only popover menu
        with c_mob_menu:
            with st.popover("☰ Menu"):
                st.page_link("app.py", label="Overview", use_container_width=True)
                st.page_link("pages/1_Research_Library.py", label="Research Library", use_container_width=True)
                st.page_link("pages/2_Paper_Intelligence.py", label="Paper Intelligence", use_container_width=True)
                st.page_link("pages/3_Comparative_Analysis.py", label="Comparative Analysis", use_container_width=True)
                st.page_link("pages/4_Research_Gap_Explorer.py", label="Research Gap Explorer", use_container_width=True)
                st.markdown("---")
                if st.button("Reset Workspace", key="mob_reset_ws", use_container_width=True):
                    reset_workspace_data()
                    st.rerun()

        # Auth actions
        if is_guest:
            with c_signin:
                if st.button("Sign in", key="top_sign_in", use_container_width=True):
                    logout_user()
                    st.session_state["auth_default_tab"] = "signin"
                    try:
                        st.switch_page("app.py")
                    except Exception:
                        st.rerun()
            with c_reg:
                if st.button("Register", key="top_register", type="primary", use_container_width=True):
                    logout_user()
                    st.session_state["auth_default_tab"] = "register"
                    try:
                        st.switch_page("app.py")
                    except Exception:
                        st.rerun()
        else:
            with c_signout:
                safe_email = html.escape(str(user.get("email", "")))
                safe_role = html.escape(str(user.get("role", "Researcher")))
                safe_joined = html.escape(str(user.get("created_at", "")))
                with st.popover(f"{initials} · Account", use_container_width=True):
                    render_html(f"""
                    <div style="padding:4px 2px 10px 2px;">
                        <div style="color:#F8FAFC; font-weight:700; font-size:14px;">{html.escape(full_name)}</div>
                        <div style="color:#94A3B8; font-size:12px; margin-top:2px;">{safe_email}</div>
                        <div style="margin-top:8px;">{status_badge(safe_role, "emerald")}</div>
                        <div style="font-family:'JetBrains Mono', monospace; color:#64748B; font-size:10px; margin-top:8px;">
                            PAPERS: {len(papers)}{f' · JOINED {safe_joined}' if safe_joined else ''}
                        </div>
                    </div>
                    """)
                    st.markdown("---")
                    if st.button("Sign out", key="top_sign_out", type="primary", use_container_width=True):
                        logout_user()
                        try:
                            st.switch_page("app.py")
                        except Exception:
                            st.rerun()


def page_header(
    eyebrow: str,
    title: str,
    description: str,
    banner_variant: str = "overview",
) -> None:
    """Renders a clean editorial module header with responsive display typography."""
    safe_eyebrow = html.escape(eyebrow)
    safe_title = html.escape(title)
    safe_desc = html.escape(description)

    render_html(f"""
    <div style="padding: 22px 4px 12px 4px; margin-bottom: 10px;">
        <div style="
            font-family:'JetBrains Mono', monospace;
            color:#10B981;
            font-size:11px;
            letter-spacing:1.8px;
            font-weight:600;
            margin-bottom:8px;">
            {safe_eyebrow}
        </div>
        <h1 style="
            font-family:'Plus Jakarta Sans', sans-serif;
            color:#F8FAFC;
            font-size:clamp(30px, 5vw, 46px);
            font-weight:800;
            line-height:1.08;
            letter-spacing:-0.04em;
            margin:0 0 10px 0;">
            {safe_title}
        </h1>
        <p style="
            color:#94A3B8;
            font-size:15px;
            line-height:1.6;
            max-width:680px;
            margin:0;">
            {safe_desc}
        </p>
    </div>
    """)


def section_header(index: str, title: str, subtitle: str = "") -> None:
    """Renders a clean editorial section header with responsive display typography."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    sub_html = (
        f'<p style="color:#94A3B8; font-size:14.5px; margin:6px 0 0 0; line-height:1.55;">{safe_sub}</p>'
        if safe_sub
        else ""
    )

    render_html(f"""
    <div style="margin: 28px 0 16px 0;">
        <h2 style="
            font-family:'Plus Jakarta Sans', sans-serif;
            color:#F8FAFC;
            font-size:clamp(24px, 4vw, 32px);
            font-weight:800;
            letter-spacing:-0.035em;
            line-height:1.15;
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
    <div class="lv-card" style="padding:18px 20px;">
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
            font-size:clamp(28px, 4.5vw, 36px);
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
        padding:32px 20px;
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
            font-size:19px;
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