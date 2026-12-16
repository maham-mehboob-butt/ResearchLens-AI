"""
Gemini AI Research Intelligence Engine for ResearchLens AI.
Provides structured, schema-validated academic synthesis using google-genai.
"""

import json
import os
import re
import time
from datetime import datetime, timezone
from typing import Any
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

PREFERRED_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.0-flash",
]


class AIEngineError(Exception):
    """Raised when the Gemini API key is missing or synthesis fails."""


def _get_client() -> genai.Client:
    """Initializes the Google GenAI client using session override, st.secrets (Cloud), or .env (local)."""
    load_dotenv(override=True)
    api_key = str(st.session_state.get("custom_gemini_api_key") or "").strip()

    if not api_key:
        try:
            if "GEMINI_API_KEY" in st.secrets:
                api_key = str(st.secrets["GEMINI_API_KEY"])
        except Exception:
            pass

    if not api_key:
        api_key = os.getenv("GEMINI_API_KEY", "")

    api_key = api_key.strip().strip('"').strip("'")

    if not api_key or len(api_key) < 10:
        raise AIEngineError(
            "GEMINI_API_KEY is missing or empty. Please add your key in "
            "Streamlit Cloud → Settings → Secrets as: GEMINI_API_KEY = \"your_key_here\"."
        )
    return genai.Client(api_key=api_key)


def _discover_available_models(client: genai.Client) -> list[str]:
    """
    Combines preferred Gemini models with dynamically discovered generateContent
    models supported by the user's API key so 404/503 errors never block synthesis.
    """
    candidates = list(PREFERRED_MODELS)
    try:
        for m in client.models.list():
            name = getattr(m, "name", "") or ""
            clean_name = name.replace("models/", "")
            methods = getattr(m, "supported_actions", None) or getattr(
                m, "supported_generation_methods", []
            ) or []
            if (
                "gemini" in clean_name.lower()
                and "embedding" not in clean_name.lower()
                and "image" not in clean_name.lower()
                and "tts" not in clean_name.lower()
                and (not methods or "generateContent" in methods)
                and clean_name not in candidates
            ):
                candidates.append(clean_name)
    except Exception:
        pass
    return candidates


def _parse_json_response(raw_text: str) -> dict[str, Any]:
    """Safely parses JSON output from Gemini, stripping accidental markdown code fences."""
    cleaned = (raw_text or "").strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise AIEngineError(f"AI returned malformed JSON structure: {exc}") from exc


def _generate_structured_json(
    client: genai.Client,
    prompt: str,
    temperature: float = 0.2,
) -> dict[str, Any]:
    """
    Executes structured JSON generation with automatic model failover across
    404 (not found), 503 (high demand / overloaded), and 429 (rate limit) errors.
    """
    last_error: Exception | None = None
    candidates = _discover_available_models(client)

    for model_id in candidates:
        try:
            response = client.models.generate_content(
                model=model_id,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=temperature,
                ),
            )
            parsed = _parse_json_response(response.text)
            parsed["_model_used"] = model_id
            return parsed
        except AIEngineError:
            raise
        except Exception as exc:
            last_error = exc
            err_msg = str(exc).lower()
            if "api_key_invalid" in err_msg or "api key not valid" in err_msg:
                raise AIEngineError(
                    "Google rejected the configured GEMINI_API_KEY as invalid or expired. "
                    "Generate a fresh key at aistudio.google.com/apikey and update Streamlit Cloud → Settings → Secrets."
                ) from exc
            retryable_tokens = (
                "not found",
                "404",
                "is not supported",
                "invalid model",
                "503",
                "unavailable",
                "high demand",
                "overloaded",
                "429",
                "resource_exhausted",
            )
            if any(token in err_msg for token in retryable_tokens):
                time.sleep(0.6)
                continue
            raise AIEngineError(f"Gemini API error ({model_id}): {exc}") from exc

    raise AIEngineError(
        "All available Gemini models are currently experiencing high demand or are unavailable. "
        f"Please wait 15–30 seconds and try again. (Last error: {last_error})"
    )


def _truncate_corpus_text(text: str, max_chars: int = 85000) -> str:
    """Bounds input text length while preserving beginning and conclusion context."""
    if len(text) <= max_chars:
        return text
    head_len = int(max_chars * 0.72)
    tail_len = max_chars - head_len
    return (
        text[:head_len]
        + "\n\n[... MIDDLE SECTION TRUNCATED FOR CONTEXT WINDOW ...]\n\n"
        + text[-tail_len:]
    )


def analyze_single_paper(paper: dict[str, Any]) -> dict[str, Any]:
    """
    Performs deep academic intelligence extraction on a single paper.
    Returns structured JSON with research questions, methodology, findings,
    limitations, key concepts, and page-referenced verbatim evidence.
    """
    client = _get_client()
    bounded_text = _truncate_corpus_text(paper.get("full_text", ""), max_chars=90000)

    prompt = f"""
You are a senior academic research scientist analyzing a scholarly publication.
Analyze the following page-indexed paper text rigorously. Do NOT invent facts or citations not grounded in the text.

Paper Title: {paper.get('title', paper.get('name'))}
Authors: {paper.get('authors', 'Unspecified')}
Total Pages: {paper.get('page_count', 0)}

Return a valid JSON object matching this exact schema:
{{
  "executive_summary": "A concise 3-4 sentence scholarly synthesis of the paper's core contribution.",
  "domain_tags": ["3 to 5 specific academic subfields or keywords"],
  "research_questions": [
    "Explicit or primary research question / hypothesis investigated"
  ],
  "methodology": {{
    "approach": "Qualitative / Quantitative / Mixed-Methods / Theoretical / Experimental",
    "design_details": "Detailed explanation of experimental setup, dataset, sample size, or analytical framework",
    "evaluation_metrics": ["List of metrics, statistical tests, or validation benchmarks used"]
  }},
  "key_findings": [
    "Major empirical or theoretical finding with concrete results"
  ],
  "contributions": [
    "Novel scholarly, methodological, or practical contribution"
  ],
  "limitations": [
    "Explicitly acknowledged or methodologically evident limitation"
  ],
  "key_concepts": [
    {{
      "term": "Core theoretical construct or technical term",
      "definition": "Concise context-specific explanation from the paper"
    }}
  ],
  "page_evidence": [
    {{
      "page": 1,
      "claim": "Important analytical claim or result supported on this page",
      "quote": "Short verbatim excerpt or precise data point from the page"
    }}
  ],
  "rigor_scores": {{
    "methodological_rigor": 85,
    "empirical_evidence": 80,
    "theoretical_depth": 78,
    "novelty": 82,
    "reproducibility": 75
  }}
}}

PAPER TEXT:
{bounded_text}
"""

    result = _generate_structured_json(client, prompt, temperature=0.2)
    result["analyzed_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    result["paper_id"] = paper.get("id")
    return result


def compare_papers(
    selected_papers: list[dict[str, Any]],
    analyses_map: dict[str, Any],
) -> dict[str, Any]:
    """
    Synthesizes a structured multi-paper comparative analysis across 2 or more studies.
    """
    if len(selected_papers) < 2:
        raise AIEngineError("Select at least 2 papers to run a Comparative Analysis.")

    client = _get_client()

    corpus_digest = []
    for paper in selected_papers:
        pid = paper["id"]
        analysis = analyses_map.get(pid)
        if analysis:
            digest = {
                "paper_id": pid,
                "title": paper.get("title", paper.get("name")),
                "authors": paper.get("authors"),
                "page_count": paper.get("page_count"),
                "summary": analysis.get("executive_summary"),
                "research_questions": analysis.get("research_questions"),
                "methodology": analysis.get("methodology"),
                "key_findings": analysis.get("key_findings"),
                "limitations": analysis.get("limitations"),
                "rigor_scores": analysis.get("rigor_scores"),
            }
        else:
            digest = {
                "paper_id": pid,
                "title": paper.get("title", paper.get("name")),
                "authors": paper.get("authors"),
                "page_count": paper.get("page_count"),
                "excerpt": _truncate_corpus_text(paper.get("full_text", ""), max_chars=18000),
            }
        corpus_digest.append(digest)

    prompt = f"""
You are a senior academic peer reviewer conducting a cross-study comparative synthesis.
Compare the following {len(selected_papers)} research papers rigorously. Ground every point in the provided papers.

Return a valid JSON object matching this exact schema:
{{
  "synthesis_overview": "High-level scholarly synthesis comparing the trajectory, consensus, and tension across these studies.",
  "comparison_matrix": [
    {{
      "paper_title": "Short title of the paper",
      "primary_focus": "Core problem addressed",
      "methodology_type": "Research design & data/model approach",
      "key_outcome": "Primary empirical or theoretical conclusion",
      "major_limitation": "Key boundary condition or weakness"
    }}
  ],
  "methodological_comparison": "Detailed paragraph comparing experimental designs, datasets, assumptions, and analytical rigor.",
  "theoretical_frameworks": "Paragraph contrasting underlying theories, conceptual models, or paradigms.",
  "key_similarities": [
    "Point of empirical or conceptual convergence across the studies"
  ],
  "key_differences": [
    "Point of methodological divergence, conflicting results, or differing scope"
  ],
  "dimension_scores": [
    {{
      "paper_title": "Short title of the paper",
      "methodological_rigor": 84,
      "empirical_depth": 80,
      "theoretical_novelty": 79,
      "generalizability": 74,
      "clarity_reproducibility": 82
    }}
  ]
}}

PAPERS DATA:
{json.dumps(corpus_digest, indent=2)}
"""

    result = _generate_structured_json(client, prompt, temperature=0.25)
    result["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    result["paper_titles"] = [p.get("title", p.get("name")) for p in selected_papers]
    return result


def explore_research_gaps(
    papers: list[dict[str, Any]],
    analyses_map: dict[str, Any],
) -> dict[str, Any]:
    """
    Analyzes the workspace corpus to detect underexplored research frontiers,
    recurring limitations, cross-paper contradictions, and a topic relationship graph.
    """
    if len(papers) < 2:
        raise AIEngineError("At least 2 research papers are required to map cross-corpus research gaps.")

    client = _get_client()

    corpus_summary = []
    for paper in papers:
        pid = paper["id"]
        analysis = analyses_map.get(pid)
        if analysis:
            corpus_summary.append(
                {
                    "title": paper.get("title", paper.get("name")),
                    "tags": analysis.get("domain_tags", []),
                    "summary": analysis.get("executive_summary"),
                    "findings": analysis.get("key_findings", []),
                    "limitations": analysis.get("limitations", []),
                }
            )
        else:
            corpus_summary.append(
                {
                    "title": paper.get("title", paper.get("name")),
                    "excerpt": _truncate_corpus_text(paper.get("full_text", ""), max_chars=14000),
                }
            )

    prompt = f"""
You are a principal investigator identifying high-impact research gaps across an academic literature corpus.
Analyze the following {len(papers)} papers and uncover underexplored problems, systemic methodological limitations,
contradictions between studies, actionable future research directions, and conceptual topic connections.

Return a valid JSON object matching this exact schema:
{{
  "landscape_summary": "Strategic overview of the current maturity and blind spots of this research collection.",
  "underexplored_areas": [
    {{
      "title": "Concise title of the underexplored research gap",
      "severity": "High | Medium",
      "description": "Why this area remains unaddressed across the analyzed papers",
      "supporting_evidence": "Which papers touch the boundary of this gap and what they miss"
    }}
  ],
  "systemic_limitations": [
    {{
      "theme": "Recurring methodological, dataset, or theoretical limitation",
      "affected_papers": ["Titles of papers exhibiting this limitation"],
      "impact": "How this constrains external validity or real-world deployment"
    }}
  ],
  "contradictions": [
    {{
      "topic": "Point of contention or conflicting finding",
      "perspectives": "How different papers in the corpus disagree or diverge"
    }}
  ],
  "future_opportunities": [
    {{
      "proposal_title": "Actionable follow-up research study title",
      "proposed_methodology": "Recommended study design, dataset, or hybrid approach",
      "expected_impact": "Scientific or practical significance"
    }}
  ],
  "topic_network": {{
    "nodes": [
      {{
        "id": "Concept or Theme Name",
        "category": "Core Theme | Methodology | Research Gap",
        "weight": 10
      }}
    ],
    "edges": [
      {{
        "source": "Concept or Theme Name 1",
        "target": "Concept or Theme Name 2",
        "relation": "Short relationship label"
      }}
    ]
  }}
}}

Ensure `topic_network` has 8 to 14 well-connected nodes and valid `source`/`target` names matching `nodes[].id`.

CORPUS DATA:
{json.dumps(corpus_summary, indent=2)}
"""

    result = _generate_structured_json(client, prompt, temperature=0.3)
    result["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    result["corpus_size"] = len(papers)
    return result


def ask_paper_question(paper: dict[str, Any], question: str) -> dict[str, Any]:
    """
    Answers a custom researcher question grounded strictly in the selected paper's
    page-indexed text, returning a direct answer and supporting [Page X] citations.
    """
    clean_q = (question or "").strip()
    if len(clean_q) < 3:
        raise AIEngineError("Please enter a specific research question about this paper.")

    client = _get_client()
    bounded_text = _truncate_corpus_text(paper.get("full_text", ""), max_chars=90000)

    prompt = f"""
You are a rigorous academic research assistant answering a scholar's question about a specific manuscript.
Base your answer STRICTLY on the provided page-indexed text. If the paper does not contain the answer,
state that clearly rather than speculating.

Paper Title: {paper.get('title', paper.get('name'))}
Researcher Question: {clean_q}

Return a valid JSON object matching this exact schema:
{{
  "direct_answer": "Clear, scholarly 2-5 sentence answer citing page numbers inline like [Page 4].",
  "confidence": "High | Medium | Not Addressed in Text",
  "supporting_citations": [
    {{
      "page": 1,
      "quote": "Short verbatim excerpt or data point from the manuscript supporting the answer"
    }}
  ]
}}

PAPER TEXT:
{bounded_text}
"""

    result = _generate_structured_json(client, prompt, temperature=0.15)
    result["question"] = clean_q
    result["answered_at"] = datetime.now(timezone.utc).strftime("%H:%M UTC")
    return result