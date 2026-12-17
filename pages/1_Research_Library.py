"""
ResearchLens AI — Module 01: Research Library.
Academic PDF ingestion, metadata extraction, full-text search, and corpus management.
"""

import html
import re
import streamlit as st

from ui.theme import apply_theme
from ui.assets import get_icon, PAGE_FAVICON_SVG
from ui.components import (
    render_sidebar,
    page_header,
    section_header,
    metric_card,
    status_badge,
    empty_state,
    render_html,
)
from services.storage import init_workspace_state, save_paper, delete_paper
from services.pdf_processor import extract_pdf_document


def _clean_extracted_display_text(raw_text: str) -> str:
    """
    Cleans common PDF extraction artifacts (spaced-out banner letters, glued section headers
    like 'ARTICLEINFO' or 'ABSTRACT', and mid-sentence hard line wraps) for clean reading.
    """
    text = str(raw_text or "").strip()
    if not text:
        return ""
    # Collapse runs of single capital letters separated by spaces (e.g., "R E S E A R C H" -> "RESEARCH")
    text = re.sub(
        r"\b(?:[A-Z]\s+){3,}[A-Z]\b",
        lambda m: m.group(0).replace(" ", ""),
        text,
    )
    # Add clean breaks around glued Elsevier/academic headers
    text = re.sub(r"([.!?a-z])(ARTICLEINFO|ARTICLE INFO|ABSTRACT|KEYWORDS|INTRODUCTION|HIGHLIGHTS)\b", r"\1\n\n\2\n", text)
    text = re.sub(r"\b(ARTICLEINFO|ARTICLE INFO|ABSTRACT|KEYWORDS|INTRODUCTION|HIGHLIGHTS)\s*:", r"\n\n\1:\n", text)
    # Collapse isolated pipe characters on their own lines into clean separators
    text = re.sub(r"\n\s*\|\s*\n", " · ", text)
    # Rejoin single hard line breaks inside sentences while preserving real paragraph breaks
    text = re.sub(r"(?<![.!?:])\n(?!\n|[*•\-–—]|\d+\.|[A-Z]{4,})", " ", text)
    # Normalize spaces and excessive blank lines
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ==================================================
# PAGE CONFIGURATION & THEME
# ==================================================

st.set_page_config(
    page_title="Research Library | ResearchLens AI",
    page_icon=PAGE_FAVICON_SVG,
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_theme()
init_workspace_state()
render_sidebar()

if "library_uploader_key" not in st.session_state:
    st.session_state.library_uploader_key = 0


# ==================================================
# HEADER & CORPUS SUMMARY
# ==================================================

page_header(
    eyebrow="MODULE 01 // RESEARCH LIBRARY",
    title="Research Library",
    description=(
        "Your starting point for understanding academic research. Upload and organize scholarly "
        "papers, explore their contents and prepare them for AI-powered analysis."
    ),
    banner_variant="library",
)

papers = st.session_state.get("research_papers", [])
analyses = st.session_state.get("paper_analyses", {})

total_papers = len(papers)
total_pages = sum(int(p.get("page_count", 0) or 0) for p in papers)
total_words = sum(int(p.get("word_count", 0) or 0) for p in papers)
synthesized_count = sum(1 for p in papers if p.get("id") in analyses)

c1, c2, c3, c4 = st.columns(4, gap="medium")
with c1:
    metric_card("TOTAL DOCUMENTS", f"{total_papers}", "Papers saved in your library", "#10B981")
with c2:
    metric_card("SYNTHESIZED", f"{synthesized_count}", "Analyzed with AI insights", "#C5A059")
with c3:
    metric_card("AWAITING ANALYSIS", f"{total_papers - synthesized_count}", "Ready for Paper Intelligence", "#84A98C")
with c4:
    metric_card("INDEXED PAGES", f"{total_pages:,}", f"{total_words:,} searchable words", "#10B981")


# ==================================================
# 01. ACADEMIC PDF INGESTION
# ==================================================

section_header(
    "01",
    "Upload Your Research Papers",
    "Add academic PDFs, journal articles, conference papers or research publications to your personal research workspace.",
)

uploaded_files = st.file_uploader(
    "Drop academic PDF files here or browse local storage",
    type=["pdf"],
    accept_multiple_files=True,
    key=f"pdf_uploader_{st.session_state.library_uploader_key}",
    label_visibility="collapsed",
)

if uploaded_files:
    existing_ids = {p.get("id") for p in papers}
    new_uploads = []
    duplicate_count = 0

    with st.spinner("Extracting page-level text and indexing scholarly metadata..."):
        for uploaded in uploaded_files:
            try:
                file_bytes = uploaded.read()
                parsed_doc = extract_pdf_document(file_bytes, uploaded.name)
                if parsed_doc["id"] in existing_ids:
                    duplicate_count += 1
                    continue
                save_paper(parsed_doc)
                existing_ids.add(parsed_doc["id"])
                new_uploads.append(parsed_doc["title"])
            except ValueError as err:
                st.error(f"Extraction error ({uploaded.name}): {err}")
            except Exception as exc:
                st.error(f"Unexpected error processing '{uploaded.name}': {exc}")

    # Reset file_uploader buffer after processing so refreshes don't re-submit old files
    st.session_state.library_uploader_key += 1

    if new_uploads:
        st.session_state["last_upload_notice"] = (
            "success",
            f"Successfully indexed {len(new_uploads)} publication(s): " + ", ".join(new_uploads),
        )
        st.rerun()
    elif duplicate_count > 0:
        st.session_state["last_upload_notice"] = (
            "info",
            "Selected PDF(s) are already indexed in your Research Library.",
        )
        st.rerun()

if "last_upload_notice" in st.session_state:
    notice_type, notice_msg = st.session_state.pop("last_upload_notice")
    if notice_type == "success":
        st.success(notice_msg)
    else:
        st.info(notice_msg)


# ==================================================
# 02. SEARCH, FILTER & CORPUS DIRECTORY
# ==================================================

section_header(
    "02",
    "Your Research Collection",
    "Find your papers, explore their content and open them for deeper AI-powered analysis.",
)

if not papers:
    empty_state(
        title="Your Research Library is Empty",
        description=(
            "Your research workspace is ready. Upload your first academic paper to extract its "
            "content, explore its pages and begin understanding the research behind it."
        ),
        icon_name="library",
    )
else:
    f1, f2, f3 = st.columns([2.2, 1, 1], gap="medium")
    with f1:
        search_query = st.text_input(
            "Search repository",
            placeholder="Filter by title, author, methodology, or full-text keyword...",
            label_visibility="collapsed",
        ).strip().lower()

    with f2:
        status_filter = st.selectbox(
            "Status Filter",
            options=["All Publications", "Synthesized Only", "Awaiting Analysis"],
            label_visibility="collapsed",
        )

    with f3:
        sort_by = st.selectbox(
            "Sort Order",
            options=["Newest First", "Oldest First", "Page Count (Desc)", "Title (A–Z)"],
            label_visibility="collapsed",
        )

    # Apply filtering
    filtered_papers = []
    for p in papers:
        is_done = p.get("id") in analyses
        if status_filter == "Synthesized Only" and not is_done:
            continue
        if status_filter == "Awaiting Analysis" and is_done:
            continue

        if search_query:
            haystack = " ".join(
                [
                    str(p.get("title", "")),
                    str(p.get("name", "")),
                    str(p.get("authors", "")),
                    str(p.get("full_text", ""))[:25000],
                ]
            ).lower()
            if search_query not in haystack:
                continue

        filtered_papers.append(p)

    # Apply sorting
    if sort_by == "Newest First":
        filtered_papers = list(reversed(filtered_papers))
    elif sort_by == "Page Count (Desc)":
        filtered_papers.sort(key=lambda x: int(x.get("page_count", 0) or 0), reverse=True)
    elif sort_by == "Title (A–Z)":
        filtered_papers.sort(key=lambda x: str(x.get("title") or x.get("name", "")).lower())

    st.caption(f"Showing {len(filtered_papers)} of {len(papers)} indexed publication(s)")

    if not filtered_papers:
        empty_state(
            title="No Matching Publications",
            description="Adjust your search keywords or status filter to view documents in your library.",
            icon_name="intelligence",
        )
    else:
        doc_svg = get_icon("document", color="#10B981", size=18)

        for paper in filtered_papers:
            pid = paper.get("id", "")
            safe_title = html.escape(str(paper.get("title") or paper.get("name", "Untitled")))
            safe_filename = html.escape(str(paper.get("name", "")))
            safe_authors = html.escape(str(paper.get("authors", "Unspecified Authors")))
            safe_uploaded = html.escape(str(paper.get("uploaded_at", "")))
            safe_preview = html.escape(_clean_extracted_display_text(paper.get("preview", "")))
            p_pages = int(paper.get("page_count", 0) or 0)
            p_words = int(paper.get("word_count", 0) or 0)
            is_analyzed = pid in analyses

            badge_html = (
                status_badge("Synthesized", "emerald")
                if is_analyzed
                else status_badge("Awaiting Analysis", "gold")
            )

            with st.container(border=True):
                top_left, top_right = st.columns([3.4, 1.2], gap="medium")

                with top_left:
                    render_html(f"""
                    <div style="display:flex; align-items:flex-start; gap:12px;">
                        <div style="
                            padding:8px;
                            background:#161F1D;
                            border:1px solid #24332F;
                            border-radius:8px;
                            margin-top:2px;">
                            {doc_svg}
                        </div>
                        <div>
                            <div style="
                                font-family:'Cormorant Garamond', Georgia, serif;
                                color:#F4F1EA;
                                font-size:22px;
                                font-weight:600;
                                line-height:1.25;">
                                {safe_title}
                            </div>
                            <div style="
                                color:#84A98C;
                                font-size:12.5px;
                                margin-top:4px;">
                                {safe_authors}
                            </div>
                            <div style="
                                font-family:'JetBrains Mono', monospace;
                                color:#6E827B;
                                font-size:11px;
                                margin-top:6px;">
                                FILE: {safe_filename} &nbsp;|&nbsp; {p_pages} PAGES &nbsp;|&nbsp; {p_words:,} WORDS &nbsp;|&nbsp; ADDED {safe_uploaded}
                            </div>
                        </div>
                    </div>
                    """)

                with top_right:
                    render_html(f"""
                    <div style="text-align:right; margin-bottom:10px;">
                        {badge_html}
                    </div>
                    """)
                    btn_col1, btn_col2 = st.columns([1.6, 1], gap="small")
                    with btn_col1:
                        if st.button(
                            "Inspect / Analyze",
                            key=f"analyze_{pid}",
                            type="primary" if not is_analyzed else "secondary",
                            use_container_width=True,
                        ):
                            st.session_state["selected_paper_id"] = pid
                            st.switch_page("pages/2_Paper_Intelligence.py")
                    with btn_col2:
                        if st.button(
                            "Remove",
                            key=f"del_{pid}",
                            use_container_width=True,
                        ):
                            delete_paper(pid)
                            st.rerun()

                render_html(f"""
                <div style="
                    background:#0D1312;
                    border-left:2px solid #2F5247;
                    padding:10px 14px;
                    margin-top:12px;
                    border-radius:0 8px 8px 0;
                    color:#9FB0AA;
                    font-size:12.5px;
                    line-height:1.6;">
                    <span style="
                        font-family:'JetBrains Mono', monospace;
                        color:#84A98C;
                        font-size:10px;
                        letter-spacing:1.2px;
                        display:block;
                        margin-bottom:4px;">
                        OPENING EXCERPT
                    </span>
                    {safe_preview}
                </div>
                """)

                with st.expander("Inspect Page-Indexed Document Text"):
                    pages_list = paper.get("pages", [])
                    if pages_list:
                        nav_c1, nav_c2 = st.columns([1.4, 2.6], vertical_alignment="center")
                        with nav_c1:
                            page_num = st.selectbox(
                                "Select Page",
                                options=[pg["page_number"] for pg in pages_list],
                                format_func=lambda n: f"Page {n} of {p_pages}",
                                key=f"pg_sel_{pid}",
                                label_visibility="collapsed",
                            )
                        selected_pg = next(
                            (pg for pg in pages_list if pg["page_number"] == page_num),
                            pages_list[0],
                        )
                        cleaned_page_text = _clean_extracted_display_text(selected_pg.get("text", ""))
                        pg_word_count = len(cleaned_page_text.split())
                        with nav_c2:
                            render_html(f"""
                            <div style="
                                font-family:'JetBrains Mono', monospace;
                                color:#84A98C;
                                font-size:11px;
                                text-align:right;">
                                PAGE {page_num} OF {p_pages} &nbsp;·&nbsp; ~{pg_word_count:,} WORDS INDEXED
                            </div>
                            """)
                        render_html(f"""
                        <div style="
                            background:#0A0E0D;
                            border:1px solid #1E2624;
                            border-left:3px solid #10B981;
                            border-radius:10px;
                            padding:20px 22px;
                            max-height:320px;
                            overflow-y:auto;
                            color:#CBD5E1;
                            font-family:'Plus Jakarta Sans', sans-serif;
                            font-size:13.5px;
                            line-height:1.78;
                            white-space:pre-wrap;
                            margin-top:8px;">{html.escape(cleaned_page_text)}</div>
                        """)