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
    recurring limitations, validated empirical contradictions, student-scoped future
    study proposals, and a topic network graph.
    """
    if len(papers) < 2:
        raise AIEngineError("At least two papers are required for cross-corpus research gap detection.")

    client = _get_client()
    per_paper_budget = max(9000, int(78000 / len(papers)))
    evidence_char_budget = max(1600, int(per_paper_budget * 0.32))

    synthesized_count = 0
    indexed_only_count = 0
    corpus_summary = []

    for paper in papers:
        pid = paper.get("id", "")
        analysis = existing_analyses.get(pid)
        item: dict[str, Any] = {
            "title": paper.get("title", paper.get("name")),
            "authors": paper.get("authors", "Unspecified"),
            "page_count": paper.get("page_count", 0),
        }
        if isinstance(analysis, dict) and analysis:
            synthesized_count += 1
            item["analysis_status"] = "Deeply Synthesized"
            item["summary"] = analysis.get("executive_summary")
            item["methodology"] = analysis.get("methodology")
            item["findings"] = analysis.get("key_findings")
            item["limitations"] = analysis.get("limitations")
            item["concepts"] = [
                c.get("term") for c in analysis.get("key_concepts", []) if isinstance(c, dict)
            ]

            raw_evidence = analysis.get("page_evidence")
            if isinstance(raw_evidence, list) and raw_evidence:
                bounded_evidence = []
                used_chars = 0
                for ev in raw_evidence:
                    if not isinstance(ev, dict):
                        continue
                    ev_entry = {
                        "page": ev.get("page"),
                        "claim": str(ev.get("claim") or "")[:360],
                        "quote": str(ev.get("quote") or "")[:360],
                    }
                    entry_len = len(json.dumps(ev_entry))
                    if used_chars + entry_len > evidence_char_budget:
                        break
                    bounded_evidence.append(ev_entry)
                    used_chars += entry_len
                if bounded_evidence:
                    item["page_evidence"] = bounded_evidence
        else:
            indexed_only_count += 1
            item["analysis_status"] = "Full-Text Indexed Only"
            item["excerpt"] = _truncate_corpus_text(
                paper.get("full_text", ""), max_chars=per_paper_budget
            )
        corpus_summary.append(item)

    publication_count = len(papers)
    scope_limitation = (
        f"This scan evaluates {publication_count} selected publication(s) "
        f"({synthesized_count} with structured synthesis and page-grounded evidence, "
        f"{indexed_only_count} from indexed full-text excerpts). Findings reflect gaps within this "
        "specific corpus rather than the entirety of global published literature."
    )

    prompt = f"""
You are a principal investigator and university research mentor identifying evidence-grounded research
gaps across a body of scholarly literature.
Analyze the following {publication_count} papers to uncover unexplored problem spaces, systemic
limitations, validated contradictions, and realistic student-oriented future research proposals.

STRICT EPISTEMIC & GROUNDING RULES:
1. NEVER invent manuscript evidence, quotations, sample sizes, or page numbers. Only cite `[Page N]` when `page_evidence` or explicit `[Page N]` markers appear in the input data for that paper; otherwise cite only the paper title without inventing a page number.
2. PROVENANCE DISTINCTION:
   - Use `"Author-Reported Limitation"` ONLY when the paper's authors explicitly state that limitation or boundary in their manuscript.
   - Use `"Cross-Study Inference"` when the gap or pattern is inferred by comparing multiple papers in the corpus.
   - Use `"Uncertain / Mixed Provenance"` if you cannot clearly verify whether authors explicitly stated it.
3. CONTRADICTION VALIDATION RULE:
   - Before labeling findings as contradictory, check whether the studies examine comparable variables/constructs, outcome measures, populations, and research contexts.
   - Classify each potential tension under `comparability_check` as one of:
     "Genuine Conflicting Empirical Findings" | "Different Constructs or Outcome Measures" | "Context-Dependent Findings" | "Insufficient Evidence for Direct Contradiction".
   - Do NOT force a contradiction when studies measure different variables or non-comparable outcomes; instead explain how differing contexts or constructs account for the divergence.
4. REALISTIC STUDENT SCOPE & FEASIBILITY:
   - Assign `student_scope` using one of: `"Course Project"`, `"Undergraduate Thesis"`, `"Master's Thesis"`, or `"Doctoral / Advanced Research"`.
   - Keep feasibility realistic: do NOT recommend expensive, multi-country, or multi-year longitudinal studies as a `"Course Project"` or `"Undergraduate Thesis"` without explicitly detailing practical proxy datasets or resource constraints.

Return a valid JSON object matching this exact schema (preserving all existing keys and adding the new educational/provenance fields):
{{
  "landscape_summary": "3-4 sentence strategic assessment of the current state and maturity of this literature corpus.",
  "underexplored_areas": [
    {{
      "title": "Concise title of the research gap",
      "severity": "High | Medium",
      "description": "Detailed explanation of what remains unstudied or unresolved across these papers",
      "supporting_evidence": "Which papers expose this boundary and why (grounded strictly in corpus data)",
      "evidence_basis": "Author-Reported Limitation | Cross-Study Inference | Uncertain / Mixed Provenance",
      "source_papers": ["Paper Title (Page N if verified in input, otherwise Paper Title only)"],
      "student_explanation": "Accessible 2-3 sentence explanation of why this gap matters to university students and emerging researchers"
    }}
  ],
  "systemic_limitations": [
    {{
      "theme": "Recurring methodological or dataset bottleneck across multiple studies",
      "affected_papers": ["Titles of papers exhibiting this limitation"],
      "impact": "How this constrains external validity or real-world deployment",
      "evidence_basis": "Author-Reported Limitation | Cross-Study Inference | Uncertain / Mixed Provenance",
      "source_papers": ["Paper Title (Page N if verified, otherwise Paper Title)"],
      "student_explanation": "Clear explanation for students of why this recurring limitation weakens confidence or generalizability"
    }}
  ],
  "contradictions": [
    {{
      "topic": "Point of contention, divergence, or apparent disagreement",
      "perspectives": "How different papers in the corpus report or frame their findings",
      "comparability_check": "Genuine Conflicting Empirical Findings | Different Constructs or Outcome Measures | Context-Dependent Findings | Insufficient Evidence for Direct Contradiction",
      "shared_constructs": "Variables, themes, or populations shared across the compared studies (or 'Not clearly comparable')",
      "differing_contexts": "Differences in methodology, sample population, timeframe, or outcome metrics across the studies",
      "interpretation": "Balanced methodological explanation for students on whether this is a true empirical conflict or a difference in study design/context"
    }}
  ],
  "future_opportunities": [
    {{
      "proposal_title": "Actionable follow-up research study title",
      "research_question": "Specific, testable research question driving the proposed study",
      "research_objective": "Clear statement of what the proposed study aims to establish or evaluate",
      "proposed_methodology": "Recommended study design, analytical approach, or evaluation strategy",
      "data_requirements": "Specific datasets, participant samples, or instruments needed to execute the study",
      "feasibility_notes": "Realistic assessment of time, compute, ethics, or data-access requirements",
      "student_scope": "Course Project | Undergraduate Thesis | Master's Thesis | Doctoral / Advanced Research",
      "expected_impact": "Scientific, educational, or practical significance"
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
    result = _normalize_research_gaps(
        result,
        publication_count=publication_count,
        synthesized_count=synthesized_count,
        indexed_only_count=indexed_only_count,
        scope_limitation=scope_limitation,
    )
    result["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    result["corpus_size"] = publication_count
    return result


def _normalize_research_gaps(
    raw_result: dict[str, Any],
    publication_count: int | None = None,
    synthesized_count: int | None = None,
    indexed_only_count: int | None = None,
    scope_limitation: str | None = None,
) -> dict[str, Any]:
    """
    Validates and normalizes both legacy and educational/provenance JSON fields for
    Research Gap Explorer so saved legacy reports and newly generated scans share
    safe types and defaults without fabricating ungrounded evidence.
    """
    data = dict(raw_result or {})

    data["landscape_summary"] = str(data.get("landscape_summary") or "")

    # Normalize underexplored_areas
    raw_gaps = data.get("underexplored_areas")
    if not isinstance(raw_gaps, list):
        raw_gaps = []
    normalized_gaps = []
    for g in raw_gaps:
        if not isinstance(g, dict):
            continue
        src_papers = g.get("source_papers")
        if not isinstance(src_papers, list):
            src_papers = []
        normalized_gaps.append(
            {
                "title": str(g.get("title") or "Unexplored Frontier"),
                "severity": str(g.get("severity") or "Medium"),
                "description": str(g.get("description") or ""),
                "supporting_evidence": str(g.get("supporting_evidence") or ""),
                "evidence_basis": str(g.get("evidence_basis") or "Uncertain / Mixed Provenance"),
                "source_papers": [str(s) for s in src_papers if str(s).strip()],
                "student_explanation": str(g.get("student_explanation") or ""),
            }
        )
    data["underexplored_areas"] = normalized_gaps

    # Normalize systemic_limitations
    raw_limits = data.get("systemic_limitations")
    if not isinstance(raw_limits, list):
        raw_limits = []
    normalized_limits = []
    for lim in raw_limits:
        if not isinstance(lim, dict):
            continue
        affected = lim.get("affected_papers")
        if not isinstance(affected, list):
            affected = []
        src_papers = lim.get("source_papers")
        if not isinstance(src_papers, list):
            src_papers = [str(a) for a in affected if str(a).strip()]
        normalized_limits.append(
            {
                "theme": str(lim.get("theme") or "Systemic Limitation"),
                "affected_papers": [str(a) for a in affected if str(a).strip()],
                "impact": str(lim.get("impact") or ""),
                "evidence_basis": str(lim.get("evidence_basis") or "Uncertain / Mixed Provenance"),
                "source_papers": [str(s) for s in src_papers if str(s).strip()],
                "student_explanation": str(lim.get("student_explanation") or ""),
            }
        )
    data["systemic_limitations"] = normalized_limits

    # Normalize contradictions
    raw_cons = data.get("contradictions")
    if not isinstance(raw_cons, list):
        raw_cons = []
    normalized_cons = []
    for con in raw_cons:
        if not isinstance(con, dict):
            continue
        normalized_cons.append(
            {
                "topic": str(con.get("topic") or "Point of Divergence"),
                "perspectives": str(con.get("perspectives") or ""),
                "comparability_check": str(
                    con.get("comparability_check") or "Insufficient Evidence for Direct Contradiction"
                ),
                "shared_constructs": str(con.get("shared_constructs") or ""),
                "differing_contexts": str(con.get("differing_contexts") or ""),
                "interpretation": str(con.get("interpretation") or ""),
            }
        )
    data["contradictions"] = normalized_cons

    # Normalize future_opportunities
    raw_opps = data.get("future_opportunities")
    if not isinstance(raw_opps, list):
        raw_opps = []
    normalized_opps = []
    for opp in raw_opps:
        if not isinstance(opp, dict):
            continue
        normalized_opps.append(
            {
                "proposal_title": str(opp.get("proposal_title") or "Follow-Up Research Proposal"),
                "research_question": str(opp.get("research_question") or ""),
                "research_objective": str(opp.get("research_objective") or ""),
                "proposed_methodology": str(opp.get("proposed_methodology") or ""),
                "data_requirements": str(opp.get("data_requirements") or ""),
                "feasibility_notes": str(opp.get("feasibility_notes") or ""),
                "student_scope": str(opp.get("student_scope") or "Master's Thesis"),
                "expected_impact": str(opp.get("expected_impact") or ""),
            }
        )
    data["future_opportunities"] = normalized_opps

    # Normalize topic_network
    net = data.get("topic_network")
    if not isinstance(net, dict):
        net = {"nodes": [], "edges": []}
    if not isinstance(net.get("nodes"), list):
        net["nodes"] = []
    if not isinstance(net.get("edges"), list):
        net["edges"] = []
    data["topic_network"] = net

    # Normalize corpus_scope using actual counts where provided
    existing_scope = data.get("corpus_scope") if isinstance(data.get("corpus_scope"), dict) else {}
    pub_cnt = (
        publication_count
        if publication_count is not None
        else int(existing_scope.get("publication_count") or data.get("corpus_size") or 0)
    )
    syn_cnt = (
        synthesized_count
        if synthesized_count is not None
        else int(existing_scope.get("synthesized_count") or 0)
    )
    idx_cnt = (
        indexed_only_count
        if indexed_only_count is not None
        else int(existing_scope.get("indexed_only_count") or max(pub_cnt - syn_cnt, 0))
    )
    computed_scope_note = (
        scope_limitation
        or str(existing_scope.get("scope_limitation") or "")
        or (
            f"Scoped to {pub_cnt} selected corpus manuscript(s) "
            f"({syn_cnt} deeply synthesized, {idx_cnt} full-text indexed); "
            "does not represent an exhaustive survey of the entire discipline."
        )
    )
    data["corpus_scope"] = {
        "publication_count": pub_cnt,
        "synthesized_count": syn_cnt,
        "indexed_only_count": idx_cnt,
        "scope_limitation": computed_scope_note,
    }

    data["interpretation_disclaimer"] = (
        "Research gap findings are synthesized strictly from the currently selected literature corpus. "
        "Explicit author-reported limitations differ from AI-inferred research opportunities, and a small "
        "corpus cannot establish the absence of research across an entire academic field. Students must "
        "verify key claims and page references against the original manuscripts."
    )
    return data