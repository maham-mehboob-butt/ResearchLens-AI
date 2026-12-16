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
    Uses existing deep analyses (including page_evidence) where available and supplements
    with bounded page-indexed text excerpts, producing both legacy and student-oriented
    comparative intelligence fields.
    """
    if len(papers) < 2:
        raise AIEngineError("Select at least two papers to run comparative synthesis.")

    client = _get_client()
    per_paper_budget = max(12000, int(80000 / len(papers)))
    evidence_char_budget = max(1600, int(per_paper_budget * 0.25))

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
        if isinstance(analysis, dict) and analysis:
            intel: dict[str, Any] = {
                "executive_summary": analysis.get("executive_summary"),
                "research_questions": analysis.get("research_questions"),
                "methodology": analysis.get("methodology"),
                "key_findings": analysis.get("key_findings"),
                "contributions": analysis.get("contributions"),
                "limitations": analysis.get("limitations"),
                "key_concepts": [
                    c.get("term") for c in analysis.get("key_concepts", []) if isinstance(c, dict)
                ],
            }
            raw_evidence = analysis.get("page_evidence")
            if isinstance(raw_evidence, list) and raw_evidence:
                bounded_ev = []
                used_chars = 0
                for ev in raw_evidence:
                    if not isinstance(ev, dict):
                        continue
                    ev_entry = {
                        "page": ev.get("page"),
                        "claim": str(ev.get("claim") or "")[:320],
                        "quote": str(ev.get("quote") or "")[:320],
                    }
                    entry_len = len(json.dumps(ev_entry))
                    if used_chars + entry_len > evidence_char_budget:
                        break
                    bounded_ev.append(ev_entry)
                    used_chars += entry_len
                if bounded_ev:
                    intel["page_evidence"] = bounded_ev
            block["synthesized_intelligence"] = intel

        block["text_excerpt"] = _truncate_corpus_text(
            paper.get("full_text", ""), max_chars=per_paper_budget
        )
        corpus_blocks.append(block)

    prompt = f"""
You are a senior research methodologist and university educator conducting a rigorous, evidence-grounded
cross-study comparative review of {len(papers)} scholarly publications.

STRICT EPISTEMIC & GROUNDING RULES:
1. EVIDENCE GROUNDING: Support comparative claims with source evidence. Where page-level evidence or `[Page N]` markers appear in the supplied text for research objectives, research questions, methodology, main findings, theoretical frameworks, or limitations, include `[Page N]` references. NEVER fabricate page numbers, quotations, sample characteristics, theories, or findings.
2. EPISTEMIC DISTINCTION: Clearly distinguish between:
   - Directly extracted manuscript evidence (use `"[Page N]"` when verified in text)
   - AI-generated comparative interpretation
   - Information unavailable in the supplied corpus (explicitly state `"Not clearly reported in the supplied manuscript"` when absent).
3. METHODOLOGICAL NEUTRALITY & CAUSALITY SAFEGUARDS:
   - Do NOT automatically treat one methodology as superior merely because it is more technically complex. Explain what each design can and cannot establish.
   - Do NOT claim causality from cross-sectional or purely observational studies.
   - Do NOT claim a study proves something its methodology cannot establish.
4. CONTRADICTION & CONTEXT SAFEGUARDS:
   - Avoid treating different outcome measures or constructs as direct empirical contradictions.
   - Explicitly distinguish differences in research context/sample from differences in empirical findings.
5. THEORETICAL FRAMEWORK INTEGRITY:
   - Do NOT invent theoretical frameworks. If a paper does not explicitly name a theory, mark `framework_provenance` as `"Inferred Conceptual Framing"` or `"Not Explicitly Stated"` rather than fabricating a theory name.

Return a valid JSON object matching this exact schema (preserving all existing keys and adding the new educational and methodological keys):
{{
  "synthesis_overview": "3-4 sentence macro-level synthesis explaining how these studies relate, where they converge or diverge, and how they advance the field.",
  "comparison_matrix": [
    {{
      "paper_title": "Short title of the paper",
      "primary_focus": "Core problem, objective, or hypothesis addressed (with [Page N] if verified)",
      "methodology_type": "Research paradigm, dataset, and sample/setup (with [Page N] if verified)",
      "key_outcome": "Primary empirical or theoretical finding (with [Page N] if verified)",
      "major_limitation": "Most significant methodological or scope constraint (with [Page N] if verified)"
    }}
  ],
  "key_similarities": [
    "Substantive methodological, theoretical, or empirical alignment across studies (citing paper titles and [Page N] where verified)"
  ],
  "key_differences": [
    "Substantive divergence in context, constructs, design, or empirical outcomes (distinguishing context differences from empirical conflicts)"
  ],
  "methodological_comparison": "Detailed paragraph comparing experimental/analytical designs, what each method can and cannot establish, and evaluation strategies without assuming technical complexity equals superiority.",
  "methodological_assessments": [
    {{
      "paper_title": "Short title matching comparison_matrix",
      "research_design": "Specific study design (e.g., cross-sectional survey, randomized experiment, case study, benchmark evaluation) with [Page N] if verified",
      "research_approach": "Qualitative | Quantitative | Mixed-Methods | Theoretical | Experimental",
      "data_collection_method": "How data was gathered or sourced (or 'Not clearly reported in the supplied manuscript')",
      "sample_and_context": "Participants, corpus, dataset size, and setting (or 'Not clearly reported in the supplied manuscript')",
      "analytical_techniques": "Statistical, computational, or qualitative analysis methods used",
      "methodological_strengths": "What this design establishes reliably",
      "methodological_limitations": "What this design cannot establish (e.g., causality, external validity) with [Page N] if verified",
      "suitability_for_objectives": "Why the selected methodology is appropriate for the paper's stated research objectives",
      "evidence_references": ["[Page N] citations supporting these methodological details, if verified in text"]
    }}
  ],
  "theoretical_frameworks": "Detailed paragraph comparing conceptual models and disciplinary lenses across the cohort.",
  "theoretical_framework_assessments": [
    {{
      "paper_title": "Short title matching comparison_matrix",
      "stated_frameworks": ["Explicitly named theories/models, or 'None explicitly stated'"],
      "framework_provenance": "Explicitly Stated | Inferred Conceptual Framing | Not Explicitly Stated",
      "how_theory_is_applied": "How the theory guides variables, hypotheses, or interpretation in this study",
      "role_in_relationships": "How the framework explains relationships between key constructs/variables",
      "theoretical_contributions": "How the study extends, tests, or refines the theoretical perspective",
      "evidence_references": ["[Page N] citations where theoretical framing appears, if verified"]
    }}
  ],
  "student_learning_guide": {{
    "what_both_studies_teach": "Clear synthesis of what university students can learn by reading these studies together.",
    "key_similarities_explained": "Plain-language explanation of the most important shared findings or approaches.",
    "key_differences_explained": "Plain-language explanation of why the studies differ in context, measures, or results.",
    "understanding_methodological_choices": "Accessible explanation of why the authors chose different research methods and what each method reveals.",
    "what_remains_uncertain": "Clear explanation of what cannot be concluded or generalized from these studies.",
    "lessons_for_future_research": "Practical lessons students and emerging researchers can apply when designing their own studies."
  }},
  "research_implications": {{
    "combined_contribution": "What these studies collectively contribute to scholarly understanding when synthesized together.",
    "unresolved_questions": [
      "Specific open question emerging directly from tensions or boundaries in these selected papers"
    ],
    "future_research_directions": [
      "Concrete next-step study direction grounded directly in the gaps of these selected papers"
    ]
  }},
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
    result = _normalize_comparative_analysis(result, papers)
    result["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    result["paper_ids"] = [p.get("id") for p in papers]
    result["paper_titles"] = [p.get("title", p.get("name")) for p in papers]
    return result


def _normalize_comparative_analysis(
    raw_result: dict[str, Any],
    papers: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """
    Validates and normalizes both legacy and upgraded educational/methodological/theoretical
    fields in comparative reports so older cached reports and newly synthesized comparisons
    share consistent types and safe defaults without fabricating ungrounded claims.
    """
    data = dict(raw_result or {})

    data["synthesis_overview"] = str(data.get("synthesis_overview") or "")
    data["methodological_comparison"] = str(data.get("methodological_comparison") or "")
    data["theoretical_frameworks"] = str(data.get("theoretical_frameworks") or "")

    # Preserve existing comparison_matrix
    raw_matrix = data.get("comparison_matrix")
    if not isinstance(raw_matrix, list):
        raw_matrix = []
    data["comparison_matrix"] = [
        {
            "paper_title": str(row.get("paper_title") or "Untitled Publication"),
            "primary_focus": str(row.get("primary_focus") or ""),
            "methodology_type": str(row.get("methodology_type") or ""),
            "key_outcome": str(row.get("key_outcome") or ""),
            "major_limitation": str(row.get("major_limitation") or ""),
        }
        for row in raw_matrix
        if isinstance(row, dict)
    ]

    # Preserve existing key_similarities & key_differences
    data["key_similarities"] = [
        str(s) for s in (data.get("key_similarities") or []) if str(s).strip()
    ] if isinstance(data.get("key_similarities"), list) else []

    data["key_differences"] = [
        str(d) for d in (data.get("key_differences") or []) if str(d).strip()
    ] if isinstance(data.get("key_differences"), list) else []

    # Preserve existing dimension_scores
    raw_scores = data.get("dimension_scores")
    if not isinstance(raw_scores, list):
        raw_scores = []
    normalized_scores = []
    for sc in raw_scores:
        if not isinstance(sc, dict):
            continue
        normalized_scores.append(
            {
                "paper_title": str(sc.get("paper_title") or "Study"),
                "methodological_rigor": int(sc.get("methodological_rigor") or 75),
                "empirical_depth": int(sc.get("empirical_depth") or 75),
                "theoretical_novelty": int(sc.get("theoretical_novelty") or 75),
                "generalizability": int(sc.get("generalizability") or 75),
                "clarity_reproducibility": int(sc.get("clarity_reproducibility") or 75),
            }
        )
    data["dimension_scores"] = normalized_scores

    # Normalize structured methodological_assessments
    raw_meth_assess = data.get("methodological_assessments")
    if not isinstance(raw_meth_assess, list):
        raw_meth_assess = []
    normalized_meth_assess = []
    for ma in raw_meth_assess:
        if not isinstance(ma, dict):
            continue
        ev_refs = ma.get("evidence_references")
        if not isinstance(ev_refs, list):
            ev_refs = []
        normalized_meth_assess.append(
            {
                "paper_title": str(ma.get("paper_title") or "Publication"),
                "research_design": str(ma.get("research_design") or "Not clearly reported in the supplied manuscript"),
                "research_approach": str(ma.get("research_approach") or "Not clearly reported in the supplied manuscript"),
                "data_collection_method": str(ma.get("data_collection_method") or "Not clearly reported in the supplied manuscript"),
                "sample_and_context": str(ma.get("sample_and_context") or "Not clearly reported in the supplied manuscript"),
                "analytical_techniques": str(ma.get("analytical_techniques") or "Not clearly reported in the supplied manuscript"),
                "methodological_strengths": str(ma.get("methodological_strengths") or ""),
                "methodological_limitations": str(ma.get("methodological_limitations") or ""),
                "suitability_for_objectives": str(ma.get("suitability_for_objectives") or ""),
                "evidence_references": [str(r) for r in ev_refs if str(r).strip()],
            }
        )
    data["methodological_assessments"] = normalized_meth_assess

    # Normalize structured theoretical_framework_assessments
    raw_theo_assess = data.get("theoretical_framework_assessments")
    if not isinstance(raw_theo_assess, list):
        raw_theo_assess = []
    normalized_theo_assess = []
    for ta in raw_theo_assess:
        if not isinstance(ta, dict):
            continue
        frameworks = ta.get("stated_frameworks")
        if not isinstance(frameworks, list):
            frameworks = [str(frameworks)] if frameworks else []
        ev_refs = ta.get("evidence_references")
        if not isinstance(ev_refs, list):
            ev_refs = []
        normalized_theo_assess.append(
            {
                "paper_title": str(ta.get("paper_title") or "Publication"),
                "stated_frameworks": [str(f) for f in frameworks if str(f).strip()] or ["None explicitly stated"],
                "framework_provenance": str(ta.get("framework_provenance") or "Not Explicitly Stated"),
                "how_theory_is_applied": str(ta.get("how_theory_is_applied") or "Not clearly reported in the supplied manuscript"),
                "role_in_relationships": str(ta.get("role_in_relationships") or "Not clearly reported in the supplied manuscript"),
                "theoretical_contributions": str(ta.get("theoretical_contributions") or ""),
                "evidence_references": [str(r) for r in ev_refs if str(r).strip()],
            }
        )
    data["theoretical_framework_assessments"] = normalized_theo_assess

    # Normalize student_learning_guide
    slg = data.get("student_learning_guide")
    if not isinstance(slg, dict):
        slg = {}
    data["student_learning_guide"] = {
        "what_both_studies_teach": str(slg.get("what_both_studies_teach") or ""),
        "key_similarities_explained": str(slg.get("key_similarities_explained") or ""),
        "key_differences_explained": str(slg.get("key_differences_explained") or ""),
        "understanding_methodological_choices": str(slg.get("understanding_methodological_choices") or ""),
        "what_remains_uncertain": str(slg.get("what_remains_uncertain") or ""),
        "lessons_for_future_research": str(slg.get("lessons_for_future_research") or ""),
    }

    # Normalize research_implications
    ri = data.get("research_implications")
    if not isinstance(ri, dict):
        ri = {}
    unresolved = ri.get("unresolved_questions")
    if not isinstance(unresolved, list):
        unresolved = []
    directions = ri.get("future_research_directions")
    if not isinstance(directions, list):
        directions = []
    data["research_implications"] = {
        "combined_contribution": str(ri.get("combined_contribution") or ""),
        "unresolved_questions": [str(q) for q in unresolved if str(q).strip()],
        "future_research_directions": [str(d) for d in directions if str(d).strip()],
    }

    data["interpretation_disclaimer"] = (
        "Comparative synthesis distinguishes directly extracted manuscript evidence ([Page N]) from "
        "AI-generated educational interpretations. Differences in research context or outcome measures "
        "do not necessarily constitute direct empirical contradictions, and observational designs do not "
        "establish causality. Verify critical claims against the original publications."
    )
    return data


def ask_paper_question(paper: dict[str, Any], question: str) -> dict[str, Any]:
    """
    Answers a targeted research question grounded strictly in a single paper's
    page-indexed text, returning inline [Page N] citations and verbatim quotes.
    """
    clean_q = (question or "").strip()
    if not clean_q:
        raise AIEngineError("Please enter a question about the selected manuscript.")

    client = _get_client()
    bounded_text = _truncate_corpus_text(paper.get("full_text", ""), max_chars=90000)

    prompt = f"""
You are a rigorous academic research assistant. Answer the researcher's question strictly
using the page-indexed manuscript text below. Never fabricate page numbers or quotes.
If the manuscript does not contain the answer, state that clearly.

Paper Title: {paper.get('title', paper.get('name'))}
Researcher Question: {clean_q}

Return valid JSON matching this exact schema:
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


def explore_research_gaps(
    papers: list[dict[str, Any]],
    existing_analyses: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """
    Synthesizes across the entire uploaded corpus to surface underexplored research areas,
    systemic limitations, comparability-checked contradictions, student-scoped proposals,
    and a concept-relationship network.
    """
    if len(papers) < 2:
        raise AIEngineError("Upload at least two papers to discover cross-corpus research gaps.")

    client = _get_client()
    per_paper_budget = max(9000, int(78000 / len(papers)))
    evidence_budget = max(1400, int(per_paper_budget * 0.32))
    synthesized_count = 0

    corpus_summary = []
    for p in papers:
        pid = p.get("id", "")
        analysis = existing_analyses.get(pid)
        entry: dict[str, Any] = {
            "title": p.get("title", p.get("name")),
            "authors": p.get("authors", "Unspecified"),
            "page_count": p.get("page_count", 0),
        }
        if isinstance(analysis, dict) and analysis:
            synthesized_count += 1
            entry["summary"] = analysis.get("executive_summary")
            entry["methodology"] = analysis.get("methodology")
            entry["findings"] = analysis.get("key_findings")
            entry["limitations"] = analysis.get("limitations")
            entry["concepts"] = [
                c.get("term") for c in analysis.get("key_concepts", []) if isinstance(c, dict)
            ]
            raw_ev = analysis.get("page_evidence")
            if isinstance(raw_ev, list) and raw_ev:
                bounded_ev = []
                used = 0
                for ev in raw_ev:
                    if not isinstance(ev, dict):
                        continue
                    item = {
                        "page": ev.get("page"),
                        "claim": str(ev.get("claim") or "")[:300],
                        "quote": str(ev.get("quote") or "")[:300],
                    }
                    sz = len(json.dumps(item))
                    if used + sz > evidence_budget:
                        break
                    bounded_ev.append(item)
                    used += sz
                if bounded_ev:
                    entry["page_evidence"] = bounded_ev
        else:
            entry["excerpt"] = _truncate_corpus_text(p.get("full_text", ""), max_chars=per_paper_budget)
        corpus_summary.append(entry)

    indexed_only_count = max(len(papers) - synthesized_count, 0)

    prompt = f"""
You are a principal investigator and university research mentor identifying high-impact research gaps
across a body of {len(papers)} scholarly publications ({synthesized_count} deeply synthesized, {indexed_only_count} full-text indexed).

STRICT EVIDENCE & EPISTEMIC GROUNDING RULES:
1. NEVER fabricate manuscript evidence, quotations, or page numbers. Only include `[Page N]` in `source_papers` when verified in the supplied `page_evidence` or `[Page N]` text markers.
2. Distinguish `evidence_basis` accurately:
   - Use `"Author-Reported Limitation"` ONLY when an author explicitly acknowledges the limitation or future gap in their manuscript.
   - Use `"Cross-Study Inference"` when the gap or limitation is inferred by comparing patterns across multiple papers.
   - Use `"Uncertain / Mixed Provenance"` if the distinction cannot be established reliably.
3. CONTRADICTION VALIDATION: Before labeling findings as contradictory, evaluate whether the studies examine comparable variables/constructs, outcome measures, populations, and research contexts. Classify `comparability_check` strictly as one of:
   - `"Genuine Conflicting Empirical Findings"`
   - `"Different Constructs or Outcome Measures"`
   - `"Context-Dependent Findings"`
   - `"Insufficient Evidence for Direct Contradiction"`
4. REALISTIC STUDENT PROPOSALS: Classify `student_scope` strictly as one of:
   - `"Course Project"`
   - `"Undergraduate Thesis"`
   - `"Master's Thesis"`
   - `"Doctoral / Advanced Research"`
   Keep feasibility notes realistic for that academic tier.

Return a valid JSON object matching this exact schema:
{{
  "landscape_summary": "3-4 sentence strategic assessment of the collective maturity and blind spots of this literature corpus.",
  "underexplored_areas": [
    {{
      "title": "Concise title of the research gap",
      "severity": "High | Medium",
      "evidence_basis": "Author-Reported Limitation | Cross-Study Inference | Uncertain / Mixed Provenance",
      "description": "Detailed explanation of what remains unstudied or unresolved across these papers",
      "supporting_evidence": "Which papers expose this boundary and why",
      "source_papers": ["Paper Title (Page N if verified)"],
      "student_explanation": "Accessible explanation of why this gap matters to students and researchers"
    }}
  ],
  "systemic_limitations": [
    {{
      "theme": "Recurring methodological or data limitation across the corpus",
      "evidence_basis": "Author-Reported Limitation | Cross-Study Inference | Uncertain / Mixed Provenance",
      "affected_papers": ["Titles of papers exhibiting this limitation"],
      "source_papers": ["Paper Title (Page N if verified)"],
      "impact": "How this constrains external validity or practical deployment",
      "student_explanation": "Plain-language explanation of how this limitation affects study conclusions"
    }}
  ],
  "contradictions": [
    {{
      "topic": "Point of contention or apparent divergence",
      "perspectives": "How different papers in the corpus differ",
      "comparability_check": "Genuine Conflicting Empirical Findings | Different Constructs or Outcome Measures | Context-Dependent Findings | Insufficient Evidence for Direct Contradiction",
      "shared_constructs": "Variables or constructs shared across the compared papers",
      "differing_contexts": "Differences in sample, setting, methodology, or measurement scale",
      "interpretation": "Balanced synthesis explaining whether this is a true conflict or context/measure difference"
    }}
  ],
  "future_opportunities": [
    {{
      "proposal_title": "Actionable follow-up research study title",
      "research_question": "Specific, testable research question",
      "research_objective": "Clear operational goal of the proposed study",
      "proposed_methodology": "Recommended study design, dataset, or analytical approach",
      "data_requirements": "Specific datasets, sample sizes, or instruments needed",
      "feasibility_notes": "Realistic resource, time, and ethical/practical considerations",
      "student_scope": "Course Project | Undergraduate Thesis | Master's Thesis | Doctoral / Advanced Research",
      "expected_impact": "Scientific or practical significance"
    }}
  ],
  "topic_network": {{
    "nodes": [
      {{"id": "Core Topic or Gap Name", "category": "Core Theme | Methodology | Research Gap", "weight": 10}}
    ],
    "edges": [
      {{"source": "Node ID 1", "target": "Node ID 2", "relation": "addresses | limited_by | reveals_gap"}}
    ]
  }}
}}

CORPUS INTELLIGENCE:
{json.dumps(corpus_summary, indent=2)}
"""

    result = _generate_structured_json(client, prompt, temperature=0.3)
    result = _normalize_research_gaps(result, papers, synthesized_count)
    result["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    result["corpus_size"] = len(papers)
    return result


def _normalize_research_gaps(
    raw_result: dict[str, Any],
    papers: list[dict[str, Any]] | None = None,
    synthesized_count: int | None = None,
) -> dict[str, Any]:
    """
    Validates and normalizes both legacy and upgraded provenance/student fields
    in research gap reports so older cached reports and fresh scans render cleanly.
    """
    data = dict(raw_result or {})
    total_pubs = len(papers) if isinstance(papers, list) else int(data.get("corpus_size") or 0)
    syn_pubs = int(synthesized_count) if synthesized_count is not None else 0
    idx_pubs = max(total_pubs - syn_pubs, 0)

    data["landscape_summary"] = str(data.get("landscape_summary") or "")

    # Normalize underexplored_areas
    raw_gaps = data.get("underexplored_areas")
    if not isinstance(raw_gaps, list):
        raw_gaps = []
    norm_gaps = []
    for g in raw_gaps:
        if not isinstance(g, dict):
            continue
        sp = g.get("source_papers")
        if not isinstance(sp, list):
            sp = []
        norm_gaps.append(
            {
                "title": str(g.get("title") or "Unexplored Research Frontier"),
                "severity": str(g.get("severity") or "High"),
                "evidence_basis": str(g.get("evidence_basis") or "Uncertain / Mixed Provenance"),
                "description": str(g.get("description") or ""),
                "supporting_evidence": str(g.get("supporting_evidence") or ""),
                "source_papers": [str(s) for s in sp if str(s).strip()],
                "student_explanation": str(g.get("student_explanation") or ""),
            }
        )
    data["underexplored_areas"] = norm_gaps

    # Normalize systemic_limitations
    raw_lims = data.get("systemic_limitations")
    if not isinstance(raw_lims, list):
        raw_lims = []
    norm_lims = []
    for lim in raw_lims:
        if not isinstance(lim, dict):
            continue
        aff = lim.get("affected_papers") if isinstance(lim.get("affected_papers"), list) else []
        sp = lim.get("source_papers") if isinstance(lim.get("source_papers"), list) else []
        norm_lims.append(
            {
                "theme": str(lim.get("theme") or "Recurring Limitation"),
                "evidence_basis": str(lim.get("evidence_basis") or "Uncertain / Mixed Provenance"),
                "affected_papers": [str(a) for a in aff if str(a).strip()],
                "source_papers": [str(s) for s in sp if str(s).strip()],
                "impact": str(lim.get("impact") or ""),
                "student_explanation": str(lim.get("student_explanation") or ""),
            }
        )
    data["systemic_limitations"] = norm_lims

    # Normalize contradictions
    raw_cons = data.get("contradictions")
    if not isinstance(raw_cons, list):
        raw_cons = []
    norm_cons = []
    for c in raw_cons:
        if not isinstance(c, dict):
            continue
        norm_cons.append(
            {
                "topic": str(c.get("topic") or "Cross-Study Divergence"),
                "perspectives": str(c.get("perspectives") or ""),
                "comparability_check": str(
                    c.get("comparability_check") or "Insufficient Evidence for Direct Contradiction"
                ),
                "shared_constructs": str(c.get("shared_constructs") or ""),
                "differing_contexts": str(c.get("differing_contexts") or ""),
                "interpretation": str(c.get("interpretation") or ""),
            }
        )
    data["contradictions"] = norm_cons

    # Normalize future_opportunities
    raw_opps = data.get("future_opportunities")
    if not isinstance(raw_opps, list):
        raw_opps = []
    norm_opps = []
    for opp in raw_opps:
        if not isinstance(opp, dict):
            continue
        norm_opps.append(
            {
                "proposal_title": str(opp.get("proposal_title") or "Follow-Up Research Study"),
                "research_question": str(opp.get("research_question") or ""),
                "research_objective": str(opp.get("research_objective") or ""),
                "proposed_methodology": str(opp.get("proposed_methodology") or ""),
                "data_requirements": str(opp.get("data_requirements") or ""),
                "feasibility_notes": str(opp.get("feasibility_notes") or ""),
                "student_scope": str(opp.get("student_scope") or "Master's Thesis"),
                "expected_impact": str(opp.get("expected_impact") or ""),
            }
        )
    data["future_opportunities"] = norm_opps

    # Preserve topic_network
    net = data.get("topic_network")
    if not isinstance(net, dict):
        net = {"nodes": [], "edges": []}
    data["topic_network"] = {
        "nodes": net.get("nodes") if isinstance(net.get("nodes"), list) else [],
        "edges": net.get("edges") if isinstance(net.get("edges"), list) else [],
    }

    existing_scope = data.get("corpus_scope") if isinstance(data.get("corpus_scope"), dict) else {}
    data["corpus_scope"] = {
        "publication_count": int(existing_scope.get("publication_count") or total_pubs),
        "synthesized_count": int(existing_scope.get("synthesized_count") or syn_pubs),
        "indexed_only_count": int(existing_scope.get("indexed_only_count") or idx_pubs),
        "scope_limitation": str(
            existing_scope.get("scope_limitation")
            or f"Findings reflect only the {total_pubs} uploaded publication(s) in this workspace and cannot establish the absence of studies across the broader academic literature."
        ),
    }
    data["interpretation_disclaimer"] = (
        "Findings are generated from the currently selected literature corpus. "
        "Author-reported limitations are distinct from AI-inferred research opportunities, "
        "and a small corpus cannot establish the absence of research across an entire academic field. "
        "Verify critical claims against the original manuscripts."
    )
    return data