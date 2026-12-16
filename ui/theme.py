import streamlit as st


def apply_theme() -> None:
    """
    Applies the LaunchVault-inspired Obsidian & Emerald SaaS aesthetic:
    - Deep Pitch-Obsidian canvas (#050505) with subtle radial emerald glow
    - Crisp Plus Jakarta Sans & JetBrains Mono typography
    - Full inline top navbar on desktop (> 768px) + Reset button + Sign in/out
    - Compact single-row navbar on mobile (<= 768px) with Brand + Menu popover + Sign in/out
    - Clean distraction-free inputs (hides Streamlit's 'Press Enter to submit form' hint)
    """
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        :root {
            --bg-canvas: #050505;
            --bg-surface: #0C0F0E;
            --bg-surface-elevated: #121715;
            --border-subtle: #1E2624;
            --border-active: #2D3D38;
            --emerald-primary: #10B981;
            --emerald-hover: #059669;
            --gold-accent: #C5A059;
            --text-primary: #F8FAFC;
            --text-secondary: #94A3B8;
            --text-muted: #64748B;
        }

        /* Global Canvas & Typography */
        html, body, [data-testid="stAppViewContainer"] {
            background-color: var(--bg-canvas) !important;
            background-image:
                radial-gradient(ellipse 80% 45% at 50% -10%, rgba(16, 185, 129, 0.14), transparent 70%),
                radial-gradient(rgba(148, 163, 184, 0.05) 1px, transparent 1px) !important;
            background-size: 100% 100%, 24px 24px !important;
            color: var(--text-primary) !important;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }

        [data-testid="stMain"] {
            background: transparent !important;
        }

        /* Completely hide default Streamlit top toolbar so icons never clip half-way */
        header[data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"] {
            display: none !important;
            height: 0 !important;
        }

        /* Hide default Streamlit sidebar completely (navigation lives in top bar) */
        section[data-testid="stSidebar"],
        button[data-testid="stExpandSidebarButton"],
        [data-testid="collapsedControl"] {
            display: none !important;
        }

        /* Hide Streamlit's 'Press Enter to submit form' hint inside inputs */
        [data-testid="InputInstructions"] {
            display: none !important;
        }

        .block-container {
            max-width: 1180px !important;
            padding-top: 1.1rem !important;
            padding-bottom: 4rem !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
        }

        /* Top Navigation Container */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(11, 15, 14, 0.88) !important;
            border: 1px solid var(--border-subtle) !important;
            border-radius: 16px !important;
            backdrop-filter: blur(14px) !important;
        }

        /* Top Nav Page Links */
        div[data-testid="stPageLink"] a {
            background: transparent !important;
            border: 1px solid transparent !important;
            border-radius: 999px !important;
            padding: 0.36rem 0.72rem !important;
            justify-content: center !important;
            transition: all 0.18s ease !important;
            text-decoration: none !important;
        }

        div[data-testid="stPageLink"] a p {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: 0.83rem !important;
            font-weight: 600 !important;
            color: var(--text-secondary) !important;
            margin: 0 !important;
            white-space: nowrap !important;
        }

        div[data-testid="stPageLink"] a:hover {
            background: rgba(16, 185, 129, 0.10) !important;
            border-color: rgba(16, 185, 129, 0.28) !important;
        }

        div[data-testid="stPageLink"] a:hover p,
        div[data-testid="stPageLink"] a[aria-current="page"] p {
            color: var(--text-primary) !important;
        }

        div[data-testid="stPageLink"] a[aria-current="page"] {
            background: rgba(16, 185, 129, 0.14) !important;
            border-color: rgba(16, 185, 129, 0.35) !important;
        }

        /* Primary & Secondary Pill Buttons */
        .stButton > button,
        .stFormSubmitButton > button,
        .stDownloadButton > button,
        div[data-testid="stPopover"] > button {
            border-radius: 999px !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-weight: 700 !important;
            font-size: 0.80rem !important;
            padding: 0.40rem 0.95rem !important;
            transition: all 0.18s ease !important;
            white-space: nowrap !important;
        }

        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"] {
            background: var(--emerald-primary) !important;
            color: #03150E !important;
            border: 1px solid var(--emerald-primary) !important;
            box-shadow: 0 0 22px rgba(16, 185, 129, 0.28) !important;
        }

        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover {
            background: #34D399 !important;
            border-color: #34D399 !important;
            transform: translateY(-1px) !important;
        }

        .stButton > button[kind="secondary"],
        .stDownloadButton > button,
        div[data-testid="stPopover"] > button {
            background: #121715 !important;
            color: var(--text-primary) !important;
            border: 1px solid var(--border-active) !important;
        }

        .stButton > button[kind="secondary"]:hover,
        .stDownloadButton > button:hover,
        div[data-testid="stPopover"] > button:hover {
            background: #18201D !important;
            border-color: var(--emerald-primary) !important;
        }

        /* Popover Menu Styling */
        div[data-testid="stPopoverBody"] {
            background: #0D1210 !important;
            border: 1px solid var(--border-active) !important;
            border-radius: 14px !important;
            padding: 0.65rem !important;
            min-width: 220px !important;
        }

        div[data-testid="stPopoverBody"] div[data-testid="stPageLink"] {
            display: block !important;
            margin-bottom: 4px !important;
        }

        div[data-testid="stPopoverBody"] div[data-testid="stPageLink"] a {
            justify-content: flex-start !important;
            border-radius: 10px !important;
            padding: 0.48rem 0.75rem !important;
        }

        /* Obsidian Cards & Rows */
        .lv-card {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            transition: border-color 0.2s ease, transform 0.2s ease;
        }

        .lv-card:hover {
            border-color: var(--border-active);
        }

        .lv-row {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            transition: border-color 0.2s ease, background 0.2s ease;
        }

        .lv-row:hover {
            background: var(--bg-surface-elevated);
            border-color: var(--border-active);
        }

        /* Form Inputs, Selectboxes & Tabs */
        .stTextInput input,
        .stTextArea textarea,
        div[data-baseweb="select"] > div {
            background-color: #0C100F !important;
            border: 1px solid var(--border-active) !important;
            border-radius: 10px !important;
            color: var(--text-primary) !important;
        }

        .stTextInput input:focus,
        .stTextArea textarea:focus {
            border-color: var(--emerald-primary) !important;
            box-shadow: 0 0 0 1px var(--emerald-primary) !important;
        }

        button[data-baseweb="tab"] {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-weight: 600 !important;
            color: var(--text-secondary) !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            color: var(--emerald-primary) !important;
        }

        /* File Uploader Dark Styling */
        section[data-testid="stFileUploaderDropzone"] {
            background-color: #0B0F0E !important;
            border: 1px dashed var(--border-active) !important;
            border-radius: 14px !important;
        }

        hr {
            border-color: var(--border-subtle) !important;
            margin: 1.8rem 0 !important;
        }

        /* ==============================================================
           DESKTOP (> 768px): Show 5 inline links + Reset + Sign in/out;
           Hide the mobile-only Menu popover button
           ============================================================== */
        @media (min-width: 769px) {
            div[data-testid="stPopover"] {
                display: none !important;
            }
        }

        /* ==============================================================
           MOBILE (<= 768px): Hide inline stPageLink items & Reset button;
           Keep Brand + Menu popover + Sign in/out on ONE compact row
           ============================================================== */
        @media (max-width: 768px) {
            .block-container {
                padding-top: 0.55rem !important;
                padding-left: 0.85rem !important;
                padding-right: 0.85rem !important;
            }

            /* Hide inline page links on mobile (they appear inside Menu popover) */
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPopover"]) div[data-testid="stPageLink"],
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPopover"]) .stPageLink {
                display: none !important;
            }

            /* Hide desktop Reset column on mobile (Reset lives inside Menu popover) */
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPopover"]) > div:has(button[kind="secondary"]):not(:has(div[data-testid="stPopover"])) {
                display: none !important;
            }

            /* Keep Brand, Menu popover, and Sign in/out horizontal on one row */
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPopover"]) {
                display: flex !important;
                flex-direction: row !important;
                flex-wrap: nowrap !important;
                align-items: center !important;
                justify-content: space-between !important;
                gap: 6px !important;
            }

            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPopover"]) > div {
                width: auto !important;
                flex: 0 1 auto !important;
                min-width: 0 !important;
            }

            /* Hide empty column wrappers whose stPageLink was hidden */
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPopover"]) > div:has(div[data-testid="stPageLink"]) {
                display: none !important;
            }

            .stButton > button,
            div[data-testid="stPopover"] > button {
                font-size: 0.74rem !important;
                padding: 0.32rem 0.68rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )