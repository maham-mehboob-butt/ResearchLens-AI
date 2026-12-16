import streamlit as st


def apply_theme() -> None:
    """
    Injects the LaunchVault-inspired obsidian-black + emerald SaaS design system:
    - Pure pitch-black canvas (#050505) with subtle dot-grid glow
    - Crisp geometric sans-serif display typography (Plus Jakarta Sans, -0.04em tracking)
    - Responsive floating glass top navigation bar (desktop & mobile friendly)
    - Hairline dark-slate cards (#0D1110) with smooth hover elevation
    """
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        :root {
            --bg-void: #050505;
            --bg-card: #0C0F0E;
            --bg-elevated: #121716;
            --border-hairline: #1E2624;
            --border-emerald: rgba(16, 185, 129, 0.42);
            --accent-emerald: #10B981;
            --accent-gold: #C5A059;
            --accent-sage: #84A98C;
            --text-white: #F8FAFC;
            --text-secondary: #94A3B8;
            --text-muted: #64748B;
        }

        /* =========================================================
           1. PITCH-BLACK CANVAS & GEOMETRIC SANS TYPOGRAPHY
           ========================================================= */
        html, body, [class*="css"], .stApp {
            background-color: #050505 !important;
            background-image:
                radial-gradient(circle at 50% 0%, rgba(16, 185, 129, 0.10) 0%, transparent 48%),
                radial-gradient(rgba(148, 163, 184, 0.08) 1px, transparent 1px) !important;
            background-size: 100% 100%, 26px 26px !important;
            color: var(--text-white) !important;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }

        /* Hide default Streamlit sidebar & chrome for full-bleed SaaS layout */
        #MainMenu, footer, [data-testid="stSidebar"], [data-testid="collapsedControl"],
        .stDeployButton, [data-testid="stToolbar"], [data-testid="stDecoration"],
        [data-testid="stStatusWidget"] {
            display: none !important;
        }

        header[data-testid="stHeader"] {
            background: transparent !important;
            height: 0px !important;
        }

        .block-container {
            padding-top: 1.1rem !important;
            padding-bottom: 4rem !important;
            padding-left: 2.2rem !important;
            padding-right: 2.2rem !important;
            max-width: 1180px !important;
        }

        h1, h2, h3 {
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif !important;
            color: var(--text-white) !important;
            letter-spacing: -0.035em !important;
        }

        code, pre, .mono {
            font-family: 'JetBrains Mono', monospace !important;
        }

        /* =========================================================
           2. LAUNCHVAULT GLASS CARDS & INTERACTIVE ROWS
           ========================================================= */
        .lv-card {
            background: #0C0F0E;
            border: 1px solid #1E2624;
            border-radius: 16px;
            transition: transform 0.22s ease, border-color 0.22s ease, background 0.22s ease;
        }

        .lv-card:hover {
            border-color: rgba(16, 185, 129, 0.45);
            background: #0F1413;
            transform: translateY(-2px);
        }

        .lv-row {
            background: #0C0F0E;
            border: 1px solid #1B2220;
            border-radius: 12px;
            transition: all 0.18s ease;
        }

        .lv-row:hover {
            background: #121816;
            border-color: rgba(16, 185, 129, 0.4);
        }

        /* =========================================================
           3. STREAMLIT CONTAINERS, BUTTONS & INPUTS
           ========================================================= */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #0C0F0E !important;
            border: 1px solid #1E2624 !important;
            border-radius: 16px !important;
            padding: 0.85rem 1.05rem !important;
            transition: border-color 0.2s ease;
        }

        div[data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: rgba(16, 185, 129, 0.4) !important;
        }

        /* Pill Buttons (Stripe / LaunchVault style) */
        .stButton > button {
            background-color: #111615 !important;
            color: #F8FAFC !important;
            border: 1px solid #242E2B !important;
            border-radius: 999px !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-weight: 600 !important;
            font-size: 0.82rem !important;
            padding: 0.42rem 0.95rem !important;
            white-space: nowrap !important;
            transition: all 0.18s ease !important;
        }

        .stButton > button:hover {
            background-color: #18211F !important;
            border-color: #10B981 !important;
            color: #FFFFFF !important;
        }

        .stButton > button[kind="primary"] {
            background: #10B981 !important;
            border: 1px solid #34D399 !important;
            color: #04100C !important;
            font-weight: 700 !important;
            box-shadow: 0 0 24px rgba(16, 185, 129, 0.25) !important;
        }

        .stButton > button[kind="primary"]:hover {
            background: #34D399 !important;
            box-shadow: 0 0 32px rgba(16, 185, 129, 0.4) !important;
        }

        /* Navigation Pill Links inside Top Bar */
        a[data-testid="stPageLink-NavLink"] {
            background: transparent !important;
            border: 1px solid transparent !important;
            border-radius: 999px !important;
            padding: 0.32rem 0.7rem !important;
            justify-content: center !important;
            transition: all 0.18s ease !important;
        }

        a[data-testid="stPageLink-NavLink"]:hover {
            background: #141A18 !important;
            border-color: #242E2B !important;
        }

        a[data-testid="stPageLink-NavLink"][aria-current="page"] {
            background: rgba(16, 185, 129, 0.14) !important;
            border: 1px solid rgba(16, 185, 129, 0.45) !important;
        }

        a[data-testid="stPageLink-NavLink"] p {
            color: #E2E8F0 !important;
            font-size: 0.80rem !important;
            font-weight: 600 !important;
            white-space: nowrap !important;
        }

        /* Inputs, Selectboxes & Expanders */
        label[data-testid="stWidgetLabel"] p {
            color: #94A3B8 !important;
            font-size: 0.82rem !important;
            font-weight: 600 !important;
        }

        .stTextInput input, .stTextArea textarea,
        .stSelectbox div[data-baseweb="select"] > div,
        .stMultiSelect div[data-baseweb="select"] > div {
            background-color: #0F1413 !important;
            border: 1px solid #242E2B !important;
            border-radius: 10px !important;
            color: #F8FAFC !important;
            -webkit-text-fill-color: #F8FAFC !important;
        }

        .stSelectbox div[data-baseweb="select"] span,
        .stSelectbox div[data-baseweb="select"] div,
        .stSelectbox svg {
            color: #F8FAFC !important;
            fill: #F8FAFC !important;
        }

        ul[data-baseweb="menu"], div[data-baseweb="popover"] > div {
            background-color: #0F1413 !important;
            border: 1px solid #242E2B !important;
        }

        ul[data-baseweb="menu"] li {
            color: #E2E8F0 !important;
        }

        ul[data-baseweb="menu"] li:hover,
        ul[data-baseweb="menu"] li[aria-selected="true"] {
            background-color: #192622 !important;
            color: #FFFFFF !important;
        }

        .stTextArea textarea:disabled {
            background-color: #090C0B !important;
            color: #E2E8F0 !important;
            -webkit-text-fill-color: #E2E8F0 !important;
            opacity: 1 !important;
            border: 1px solid #1E2624 !important;
            line-height: 1.65 !important;
        }

        details[data-testid="stExpander"] {
            background-color: #0C0F0E !important;
            border: 1px solid #1E2624 !important;
            border-radius: 12px !important;
        }

        details[data-testid="stExpander"] summary,
        details[data-testid="stExpander"] summary:hover {
            background-color: #111615 !important;
            color: #F8FAFC !important;
            font-weight: 600 !important;
        }

        section[data-testid="stFileUploaderDropzone"] {
            background-color: #0C0F0E !important;
            border: 1px dashed rgba(16, 185, 129, 0.45) !important;
            border-radius: 16px !important;
        }

        section[data-testid="stFileUploaderDropzone"] small,
        section[data-testid="stFileUploaderDropzone"] span,
        section[data-testid="stFileUploaderDropzone"] div {
            color: #94A3B8 !important;
        }

        /* Fix white Browse/Upload button inside File Uploader & white Download buttons */
        section[data-testid="stFileUploaderDropzone"] button,
        div[data-testid="stDownloadButton"] > button {
            background-color: #111715 !important;
            color: #F8FAFC !important;
            -webkit-text-fill-color: #F8FAFC !important;
            border: 1px solid rgba(16, 185, 129, 0.45) !important;
            border-radius: 999px !important;
            font-weight: 600 !important;
            padding: 0.45rem 1.15rem !important;
            transition: all 0.18s ease !important;
        }

        section[data-testid="stFileUploaderDropzone"] button:hover,
        div[data-testid="stDownloadButton"] > button:hover {
            background-color: #182320 !important;
            border-color: #10B981 !important;
            color: #FFFFFF !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            border-bottom: 1px solid #1E2624;
        }

        .stTabs [data-baseweb="tab"] {
            color: #94A3B8 !important;
            font-weight: 600 !important;
            font-size: 0.85rem !important;
        }

        .stTabs [aria-selected="true"] {
            color: #F8FAFC !important;
            border-bottom: 2px solid #10B981 !important;
            background-color: rgba(16, 185, 129, 0.08) !important;
        }

        .stProgress > div > div > div > div {
            background: linear-gradient(90deg, #059669 0%, #10B981 100%) !important;
        }

        hr {
            border-color: #1A201E !important;
            margin: 1.8rem 0 !important;
        }

        /* =========================================================
           4. MOBILE RESPONSIVE OVERRIDES (PHONES < 768px)
           ========================================================= */
        @media (max-width: 768px) {
            .block-container {
                padding-top: 0.65rem !important;
                padding-left: 0.9rem !important;
                padding-right: 0.9rem !important;
            }

            /* Keep top navbar compact & horizontal on mobile instead of tall vertical stack */
            div[data-testid="stVerticalBlockBorderWrapper"]:first-of-type {
                padding: 0.55rem 0.7rem !important;
                border-radius: 14px !important;
            }

            div[data-testid="stVerticalBlockBorderWrapper"]:first-of-type [data-testid="stHorizontalBlock"] {
                display: flex !important;
                flex-direction: row !important;
                flex-wrap: wrap !important;
                align-items: center !important;
                gap: 4px !important;
            }

            div[data-testid="stVerticalBlockBorderWrapper"]:first-of-type [data-testid="stColumn"] {
                width: auto !important;
                flex: 1 1 auto !important;
                min-width: fit-content !important;
            }

            a[data-testid="stPageLink-NavLink"] {
                padding: 0.25rem 0.55rem !important;
            }

            a[data-testid="stPageLink-NavLink"] p {
                font-size: 0.73rem !important;
            }

            .stButton > button {
                font-size: 0.74rem !important;
                padding: 0.34rem 0.75rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )