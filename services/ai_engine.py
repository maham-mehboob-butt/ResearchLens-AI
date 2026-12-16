"""
Gemini AI Research Intelligence Engine for ResearchLens AI.
Provides structured, schema-validated academic synthesis using google-genai,
including an additive student-friendly educational interpretation layer.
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
    Returns structured JSON with existing scholarly extraction fields PLUS an additive,
    student-friendly educational interpretation layer grounded strictly in the source text.
    """
    client = _get_client()
    bounded_text = _truncate_corpus_text(paper.get("full_text", ""), max_chars=90000)

    prompt = f"""
You are an academic research scientist and university educator analyzing a scholarly publication.
Analyze the following page-indexed paper text rigorously.

STRICT GROUNDING & CLASSIFICATION RULES:
1. Do NOT invent facts, statistics, sample sizes, page numbers, or quotations not grounded in the provided text.
2. Distinguish clearly between verbatim/source-grounded facts and your educational explanations written to help university students understand the paper.
3. If specific methodological or empirical details are absent from the text, explicitly write "Not clearly reported in the manuscript" rather than guessing.
4. METHODOLOGY CLASSIFICATION RULE: Do NOT classify a study as "Mixed-Methods" unless the manuscript explicitly demonstrates BOTH qualitative research components (e.g., interviews, focus groups, thematic/content analysis of open-ended text) AND quantitative research components (e.g., statistical analysis, numerical experiments, quantitative metrics). A quantitative survey analyzed using statistical techniques MUST be classified as "Quantitative", NOT "Mixed-Methods".

Paper Title: {paper.get('title', paper.get('name'))}
Authors: {paper.get('authors', 'Unspecified')}
Total Pages: {paper.get('page_count', 0)}

Return a valid JSON object matching this exact schema (preserving all existing keys and adding the educational keys):
{{
  "executive_summary": "A concise 3-4 sentence scholarly synthesis of the paper's core contribution.",
  "domain_tags": ["3 to 5 specific academic subfields or keywords"],
  "student_guide": {{
    "paper_in_simple_language": "Clear, accurate 3-4 sentence explanation of what this study did and found in accessible language for university students.",
    "problem_being_addressed": "Plain-language explanation of the real-world or academic problem the authors set out to solve.",
    "main_discovery": "Concise, student-friendly summary of the primary takeaway or result supported by the paper.",
    "why_this_research_matters": "Why this study is meaningful for students, researchers, or practitioners in this field.",
    "what_students_should_remember": "One memorable, high-level conceptual takeaway a student should retain after reading this paper."
  }},
  "research_questions": [
    "Explicit or primary research question / hypothesis investigated"
  ],
  "research_question_explanations": [
    {{
      "question": "The corresponding research question or hypothesis from research_questions",
      "plain_explanation": "What this question is actually asking in clear, everyday academic language",
      "why_it_matters": "Why answering this question is important to the overall study"
    }}
  ],
  "methodology": {{
    "approach": "Qualitative | Quantitative | Mixed-Methods | Theoretical | Experimental",
    "design_details": "Detailed explanation of experimental setup, dataset, sample size, or analytical framework",
    "evaluation_metrics": ["List of metrics, statistical tests, or validation benchmarks used"]
  }},
  "methodology_explanation": {{
    "plain_explanation": "Student-friendly explanation of how the researchers conducted this study",
    "why_researchers_used_it": "Why this research design fits the study's goals (or 'Not clearly reported in the manuscript' if unstated)",
    "how_data_was_collected": "Clear summary of the data sources, participants, or corpus used (or 'Not clearly reported in the manuscript')",
    "how_results_were_analyzed": "Clear summary of the analytical or statistical steps used to evaluate the data (or 'Not clearly reported in the manuscript')"
  }},
  "key_findings": [
    "Major empirical or theoretical finding with concrete results"
  ],
  "findings_explained": [
    {{
      "finding": "The corresponding empirical or theoretical finding from key_findings",
      "plain_explanation": "Clear translation of what this finding means without heavy statistical or domain jargon",
      "practical_meaning": "What this result implies in practice or for future academic work (strictly grounded in the paper)"
    }}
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
      "definition": "Concise context-specific explanation from the paper",
      "plain_explanation": "Accessible student-friendly explanation of the concept",
      "study_example": "Concrete example of how this concept appears or is measured in this specific manuscript (or 'Not explicitly illustrated with a separate example in the manuscript')"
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
    result = _normalize_single_paper_analysis(result, paper)
    result["analyzed_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    result["paper_id"] = paper.get("id")
    return result


def _normalize_single_paper_analysis(
    raw_result: dict[str, Any],
    paper: dict[str, Any],
) -> dict[str, Any]:
    """
    Validates and normalizes both legacy and educational JSON fields so downstream UI
    components always receive consistent types and safe defaults without mutating
    or fabricating ungrounded claims.
    """
    data = dict(raw_result or {})

    data.setdefault("executive_summary", "")
    if not isinstance(data.get("domain_tags"), list):
        data["domain_tags"] = []
    if not isinstance(data.get("research_questions"), list):
        data["research_questions"] = []
    if not isinstance(data.get("methodology"), dict):
        data["methodology"] = {
            "approach": "Not clearly reported in the manuscript",
            "design_details": "Not clearly reported in the manuscript",
            "evaluation_metrics": [],
        }
    if not isinstance(data.get("key_findings"), list):
        data["key_findings"] = []
    if not isinstance(data.get("contributions"), list):
        data["contributions"] = []
    if not isinstance(data.get("limitations"), list):
        data["limitations"] = []
    if not isinstance(data.get("page_evidence"), list):
        data["page_evidence"] = []

    sg = data.get("student_guide")
    if not isinstance(sg, dict):
        sg = {}
    data["student_guide"] = {
        "paper_in_simple_language": str(sg.get("paper_in_simple_language") or ""),
        "problem_being_addressed": str(sg.get("problem_being_addressed") or ""),
        "main_discovery": str(sg.get("main_discovery") or ""),
        "why_this_research_matters": str(sg.get("why_this_research_matters") or ""),
        "what_students_should_remember": str(sg.get("what_students_should_remember") or ""),
    }

    rq_exp = data.get("research_question_explanations")
    if not isinstance(rq_exp, list):
        rq_exp = []
    data["research_question_explanations"] = [
        {
            "question": str(item.get("question") or ""),
            "plain_explanation": str(item.get("plain_explanation") or ""),
            "why_it_matters": str(item.get("why_it_matters") or ""),
        }
        for item in rq_exp
        if isinstance(item, dict)
    ]

    me = data.get("methodology_explanation")
    if not isinstance(me, dict):
        me = {}
    data["methodology_explanation"] = {
        "plain_explanation": str(me.get("plain_explanation") or "Not clearly reported in the manuscript"),
        "why_researchers_used_it": str(me.get("why_researchers_used_it") or "Not clearly reported in the manuscript"),
        "how_data_was_collected": str(me.get("how_data_was_collected") or "Not clearly reported in the manuscript"),
        "how_results_were_analyzed": str(me.get("how_results_were_analyzed") or "Not clearly reported in the manuscript"),
    }

    fe = data.get("findings_explained")
    if not isinstance(fe, list):
        fe = []
    data["findings_explained"] = [
        {
            "finding": str(item.get("finding") or ""),
            "plain_explanation": str(item.get("plain_explanation") or ""),
            "practical_meaning": str(item.get("practical_meaning") or ""),
        }
        for item in fe
        if isinstance(item, dict)
    ]

    raw_concepts = data.get("key_concepts")
    if not isinstance(raw_concepts, list):
        raw_concepts = []
    normalized_concepts = []
    for c in raw_concepts:
        if isinstance(c, dict):
            normalized_concepts.append(
                {
                    "term": str(c.get("term") or ""),
                    "definition": str(c.get("definition") or ""),
                    "plain_explanation": str(c.get("plain_explanation") or ""),
                    "study_example": str(c.get("study_example") or ""),
                }
            )
    data["key_concepts"] = normalized_concepts
    data["interpretation_disclaimer"] = (
        "Educational explanations are AI-generated interpretations designed to aid student comprehension; "
        "verify exact claims against the source manuscript and page-referenced quotes."
    )
    return data


def compare_papers(
    papers: list[dict[str, Any]],
    existing_analyses: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """
    Performs multi-paper comparative synthesis across 2 or more publications.
    Uses existing deep analyses where available and supplements with raw text excerpts.
    """
    if len(papers) < 2:
        raise AIEngineError("Select at least two papers to run comparative synthesis.")

    client = _get_client()
    per_paper_budget = max(12000, int(80000 / len(papers)))

    corpus_blocks = []
    for idx, paper in enumerate(papers, start=1):
        pid = paper.get("id", "")
        analysis = existing_analyses.get(pid)
        block: dict[str, Any] = {
            "paper_number": idx,
            "id": pid,
            "title": paper.get("title", paper.get("name")),
            "authors": paper.get("authors", "Unspecified"),
            "page_count": paper.get("page_count", 0),
        }
        if analysis:
            block["synthesized_intelligence"] = {
                "executive_summary": analysis.get("executive_summary"),
                "research_questions": analysis.get("research_questions"),
                "methodology": analysis.get("methodology"),
                "key_findings": analysis.get("key_findings"),
                "limitations": analysis.get("limitations"),
            }
        block["text_excerpt"] = _truncate_corpus_text(
            paper.get("full_text", ""), max_chars=per_paper_budget
        )
        corpus_blocks.append(block)

    prompt = f"""
You are a senior research methodologist conducting a rigorous cross-study comparative review.
Compare and contrast the following {len(papers)} scholarly publications across research focus,
methodology, theoretical framing, empirical outcomes, and limitations.

Return a valid JSON object matching this exact schema:
{{
  "synthesis_overview": "3-4 sentence macro-level synthesis explaining how these studies relate and advance the field.",
  "comparison_matrix": [
    {{
      "paper_title": "Short title of the paper",
      "primary_focus": "Core problem or hypothesis addressed",
      "methodology_type": "Research paradigm, dataset, and sample/setup",
      "key_outcome": "Primary empirical or theoretical finding",
      "major_limitation": "Most significant methodological or scope constraint"
    }}
  ],
  "key_similarities": [
    "Substantive methodological, theoretical, or empirical alignment across studies"
  ],
  "key_differences": [
    "Substantive divergence in approach, assumptions, dataset, or empirical conclusions"
  ],
  "methodological_comparison": "Detailed paragraph comparing experimental designs, rigor, and evaluation strategies.",
  "theoretical_frameworks": "Detailed paragraph comparing conceptual models and disciplinary lenses.",
  "dimension_scores": [
    {{
      "paper_title": "Short title matching comparison_matrix",
      "methodological_rigor": 85,
      "empirical_depth": 80,
      "theoretical_novelty": 78,
      "generalizability": 74,
      "clarity_reproducibility": 82
    }}
  ]
}}

PAPERS TO COMPARE:
{json.dumps(corpus_blocks, indent=2)}
"""

    result = _generate_structured_json(client, prompt, temperature=0.25)
    result["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    result["paper_ids"] = [p.get("id") for p in papers]
    result["paper_titles"] = [p.get("title", p.get("name")) for p in papers]
    return result


def explore_research_gaps(
    papers: list[dict[str, Any]],
    existing_analyses: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """
    Synthesizes across the entire corpus to detect underexplored research frontiers,
    recurring limitations, contradictions, future study proposals, and a topic network graph.
    """
    if len(papers) < 2:
        raise AIEngineError("At least two papers are required for cross-corpus research gap detection.")

    client = _get_client()
    per_paper_budget = max(9000, int(78000 / len(papers)))

    corpus_summary = []
    for paper in papers:
        pid = paper.get("id", "")
        analysis = existing_analyses.get(pid)
        item: dict[str, Any] = {
            "title": paper.get("title", paper.get("name")),
            "authors": paper.get("authors", "Unspecified"),
        }
        if analysis:
            item["summary"] = analysis.get("executive_summary")
            item["methodology"] = analysis.get("methodology")
            item["findings"] = analysis.get("key_findings")
            item["limitations"] = analysis.get("limitations")
            item["concepts"] = [c.get("term") for c in analysis.get("key_concepts", [])]
        else:
            item["excerpt"] = _truncate_corpus_text(
                paper.get("full_text", ""), max_chars=per_paper_budget
            )
        corpus_summary.append(item)

    prompt = f"""
You are a principal investigator identifying high-impact research gaps across a body of scholarly literature.
Analyze the following {len(papers)} papers to uncover unexplored problem spaces, systemic methodological
limitations, empirical contradictions, and actionable future research directions.

Return a valid JSON object matching this exact schema:
{{
  "landscape_summary": "3-4 sentence strategic assessment of the current state and maturity of this literature corpus.",
  "underexplored_areas": [
    {{
      "title": "Concise title of the research gap",
      "severity": "High | Medium",
      "description": "Detailed explanation of what remains unstudied or unresolved across these papers",
      "supporting_evidence": "Which papers expose this boundary and why"
    }}
  ],
  "systemic_limitations": [
    {{
      "theme": "Recurring methodological or dataset bottleneck across multiple studies",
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
    Answers a custom researcher or student question grounded strictly in the selected
    paper's page-indexed text, returning a direct answer and supporting [Page X] citations.
    """
    clean_q = (question or "").strip()
    if len(clean_q) < 3:
        raise AIEngineError("Please enter a specific research question about this paper.")

    client = _get_client()
    bounded_text = _truncate_corpus_text(paper.get("full_text", ""), max_chars=90000)

    prompt = f"""
You are a rigorous academic research assistant answering a student's or scholar's question about a specific manuscript.
Base your answer STRICTLY on the provided page-indexed text. If the paper does not contain the answer,
state that clearly rather than speculating.

Paper Title: {paper.get('title', paper.get('name'))}
Question: {clean_q}

Return a valid JSON object matching this exact schema:
{{
  "direct_answer": "Clear, accessible, scholarly 2-5 sentence answer citing page numbers inline like [Page 4].",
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