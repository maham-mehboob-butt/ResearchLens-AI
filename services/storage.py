"""
Persistent workspace storage manager for ResearchLens AI.
Synchronizes local disk storage (workspace_data/) with Streamlit session_state
so research corpora and AI syntheses survive browser refreshes.
"""

import json
from pathlib import Path
from typing import Any
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BASE_DATA_DIR = PROJECT_ROOT / "workspace_data"


def _get_user_dir() -> Path:
    """Returns the isolated workspace folder for the currently logged-in researcher."""
    user = st.session_state.get("auth_user") or {}
    uid = user.get("user_id", "default_workspace")
    if uid == "default_workspace":
        return BASE_DATA_DIR
    return BASE_DATA_DIR / "users" / uid


def _get_paths() -> tuple[Path, Path, Path, Path]:
    u_dir = _get_user_dir()
    return (
        u_dir / "papers.json",
        u_dir / "analyses.json",
        u_dir / "comparisons.json",
        u_dir / "gaps.json",
    )


def _ensure_storage() -> None:
    """Creates the active researcher's workspace directory and default JSON stores if absent."""
    u_dir = _get_user_dir()
    u_dir.mkdir(parents=True, exist_ok=True)
    papers_f, analyses_f, comp_f, gaps_f = _get_paths()
    for file_path, default_val in [
        (papers_f, []),
        (analyses_f, {}),
        (comp_f, []),
        (gaps_f, None),
    ]:
        if not file_path.exists():
            file_path.write_text(json.dumps(default_val, indent=2), encoding="utf-8")


def _read_json(file_path: Path, fallback: Any) -> Any:
    """Safely reads JSON data from disk with graceful corruption fallback."""
    _ensure_storage()
    try:
        raw = file_path.read_text(encoding="utf-8")
        return json.loads(raw)
    except Exception:
        return fallback


def _write_json(file_path: Path, payload: Any) -> None:
    """Atomically writes JSON data to disk."""
    _ensure_storage()
    file_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def init_workspace_state() -> None:
    """Hydrates st.session_state from the active user's persistent workspace files."""
    user = st.session_state.get("auth_user") or {}
    uid = user.get("user_id", "default_workspace")
    papers_f, analyses_f, comp_f, gaps_f = _get_paths()

    if st.session_state.get("_loaded_workspace_user") != uid:
        st.session_state.research_papers = _read_json(papers_f, [])
        st.session_state.paper_analyses = _read_json(analyses_f, {})
        st.session_state.comparative_reports = _read_json(comp_f, [])
        st.session_state.research_gaps = _read_json(gaps_f, None)
        st.session_state._loaded_workspace_user = uid


def reset_workspace_data() -> None:
    """Clears all uploaded PDFs, analyses, comparisons, and gaps for a fresh start."""
    papers_f, analyses_f, comp_f, gaps_f = _get_paths()
    st.session_state.research_papers = []
    st.session_state.paper_analyses = {}
    st.session_state.comparative_reports = []
    st.session_state.research_gaps = None
    st.session_state.pop("selected_paper_id", None)

    _write_json(papers_f, [])
    _write_json(analyses_f, {})
    _write_json(comp_f, [])
    _write_json(gaps_f, None)


def save_paper(paper_record: dict[str, Any]) -> None:
    """Adds or updates a paper record in session_state and persists to disk."""
    init_workspace_state()
    papers_f, _, _, _ = _get_paths()
    papers = st.session_state.research_papers
    existing_idx = next(
        (idx for idx, item in enumerate(papers) if item.get("id") == paper_record.get("id")),
        None,
    )
    if existing_idx is not None:
        papers[existing_idx] = paper_record
    else:
        papers.append(paper_record)

    st.session_state.research_papers = papers
    _write_json(papers_f, papers)


def delete_paper(paper_id: str) -> None:
    """Removes a paper and its associated analysis from both session_state and disk."""
    init_workspace_state()
    papers_f, analyses_f, _, _ = _get_paths()
    st.session_state.research_papers = [
        p for p in st.session_state.research_papers if p.get("id") != paper_id
    ]
    _write_json(papers_f, st.session_state.research_papers)

    if paper_id in st.session_state.paper_analyses:
        del st.session_state.paper_analyses[paper_id]
        _write_json(analyses_f, st.session_state.paper_analyses)


def save_paper_analysis(paper_id: str, analysis_data: dict[str, Any]) -> None:
    """Persists single-paper AI intelligence analysis."""
    init_workspace_state()
    _, analyses_f, _, _ = _get_paths()
    st.session_state.paper_analyses[paper_id] = analysis_data
    _write_json(analyses_f, st.session_state.paper_analyses)


def save_comparative_report(report_data: dict[str, Any]) -> None:
    """Persists a multi-paper comparative synthesis report."""
    init_workspace_state()
    _, _, comp_f, _ = _get_paths()
    reports = st.session_state.comparative_reports
    reports.insert(0, report_data)
    st.session_state.comparative_reports = reports[:15]
    _write_json(comp_f, st.session_state.comparative_reports)


def save_research_gaps(gaps_data: dict[str, Any]) -> None:
    """Persists the latest cross-corpus research gap exploration synthesis."""
    init_workspace_state()
    _, _, _, gaps_f = _get_paths()
    st.session_state.research_gaps = gaps_data
    _write_json(gaps_f, gaps_data)