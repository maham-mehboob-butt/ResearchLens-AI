<div align="center">

# ResearchLens AI

### Read deeper. Every claim sourced.

**An AI-Powered Academic Research Intelligence & Learning Platform**

Transform scholarly PDFs into structured research intelligence, evidence-grounded insights, cross-study comparisons, and potential research opportunities.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Visit%20Platform-10B981?style=for-the-badge)](https://researchlens-scholar.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Application-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Google Gemini](https://img.shields.io/badge/AI-Google%20Gemini-8E75B2?style=for-the-badge)](https://ai.google.dev/)
[![PDF Processing](https://img.shields.io/badge/PDF-PyMuPDF-3776AB?style=for-the-badge)](https://pymupdf.readthedocs.io/)

[**Live Application**]([https://researchlens-scholar.streamlit.app/](https://researchlensai-scholar.streamlit.app/)) · [**GitHub Repository**](https://github.com/maham-mehboob-butt/ResearchLens-AI)

</div>

---

## Overview

ResearchLens AI is an AI-powered academic research intelligence platform designed to help university students and researchers understand individual scholarly publications, examine relationships across multiple studies, and explore potential research opportunities.

Traditional literature reviews require researchers to manually read, organize, interpret, and compare academic publications. Identifying methodological differences, evaluating conflicting findings, and developing meaningful research questions can be particularly challenging.

ResearchLens AI brings these activities into one integrated research workspace.

Powered by Google Gemini and academic PDF processing, the platform transforms scholarly documents into structured research dossiers, page-referenced evidence, comparative synthesis, and research opportunity assessments.

Its central learning journey is:

**READ → UNDERSTAND → COMPARE → DISCOVER**

Rather than treating academic papers as isolated documents, ResearchLens AI connects their findings, methodologies, theoretical perspectives, and limitations to support deeper academic understanding.

---

## The Problem

Students and early-stage researchers frequently encounter challenges during literature reviews:

- Extracting relevant information from lengthy academic publications.
- Understanding complex research methodologies and theoretical frameworks.
- Identifying similarities and differences between scholarly studies.
- Evaluating empirical findings across different research contexts.
- Distinguishing actual contradictions from differences in constructs and measurement.
- Identifying recurring methodological limitations.
- Translating literature findings into feasible research questions.

ResearchLens AI addresses these challenges through an integrated academic research and learning workflow.

---

## Core Features

### 01. Research Command Center

A centralized workspace providing an overview of the academic research collection.

- Research document statistics.
- Indexed page and word counts.
- Analysis coverage indicators.
- Research collection overview.
- Centralized navigation across research modules.

### 02. Research Library

A document management and academic PDF processing environment.

- Multiple academic PDF uploads.
- Page-by-page text extraction using PyMuPDF.
- Document metadata extraction.
- SHA-256-based duplicate detection.
- Research document search and filtering.
- Page-level document inspection.
- Organized academic research collection.

### 03. Paper Intelligence

Transforms individual academic publications into structured research dossiers.

**Student Learning Guide**

Explains complex academic research through:
- Research problems in simple language.
- Main discoveries.
- Why the research matters.
- Key takeaways for students.

**Research Intelligence**

Extracts and organizes:
- Research questions and objectives.
- Research methodology and design.
- Sample characteristics and data collection.
- Analytical techniques.
- Empirical findings and scholarly contributions.
- Research limitations and future directions.
- Key concepts and disciplinary terminology.

**Evidence & Verification**

- Page-referenced research evidence.
- Supporting manuscript passages.
- Evidence-oriented AI explanations.
- Ask This Manuscript — page-grounded academic Q&A.

The module distinguishes extracted research information from AI-generated educational interpretations to support independent verification.

### 04. Comparative Analysis

Examines relationships across multiple academic publications through structured cross-study synthesis.

**Comparative Intelligence**
- Multi-paper research comparison.
- Structured side-by-side comparison matrices.
- Shared research themes and empirical similarities.
- Methodological and outcome divergences.
- Cross-study convergence and divergence analysis.

**Methodological Assessment**
- Research design and approach.
- Data collection methods.
- Sample characteristics and research context.
- Analytical techniques.
- Methodological strengths and limitations.
- Suitability of methods for research objectives.

**Theoretical Framework Assessment**
- Identification of theoretical frameworks.
- Explicitly stated versus inferred theoretical framing.
- Application of theories within research models.
- Theoretical contributions.
- Cross-study theoretical synthesis.

**Student Learning Guide**
- What multiple studies collectively teach.
- Key similarities explained.
- Key differences explained.
- Understanding methodological choices.
- What remains uncertain.
- Lessons for future research.

**Research Implications**
- Combined scholarly contributions.
- Unresolved research questions.
- Future research directions.

### 05. Research Gap Explorer

Explores potential research opportunities across an academic collection.

**Research Frontier Identification**
- Underexplored research areas.
- Recurring methodological limitations.
- Cross-study empirical and conceptual divergences.
- Potential research opportunities.

**Evidence & Provenance**
- Evidence basis for identified gaps.
- Supporting source publications.
- Available page-level evidence.
- Distinction between author-reported limitations and AI-inferred opportunities.
- Corpus scope and research boundary assessment.

**Comparability Assessment**
- Shared constructs.
- Differing research contexts.
- Comparability of empirical findings.
- Distinction between confirmed contradictions and insufficiently comparable results.

**Student-Scoped Research Proposals**
- Proposed research questions.
- Research objectives.
- Data requirements.
- Feasibility considerations.
- Student-level research scope.

The module acknowledges that research opportunities generated from a limited collection are preliminary and require validation against broader scholarly literature.

---

## What Makes ResearchLens AI Different?

ResearchLens AI focuses on connecting academic publications rather than simply summarizing individual documents.

Its approach combines three interconnected research intelligence capabilities.

### 1. Evidence-Grounded Intelligence

Connects extracted research information to available source passages and page references.

The platform distinguishes source-supported information from AI-generated interpretation, helping researchers verify important claims against original publications.

### 2. Cross-Study Comparative Intelligence

Examines multiple academic studies simultaneously to identify:

- Shared findings and research themes.
- Differences in research methodologies.
- Theoretical similarities and distinctions.
- Divergent empirical outcomes.
- Unresolved research questions.

### 3. Research Frontier Exploration

Analyzes patterns and limitations across the available research collection to identify potential areas for further investigation.

It also translates research opportunities into structured proposals with research questions, data requirements, feasibility considerations, and student-level scope.

---

## The Research Intelligence Workflow

```text
           ACADEMIC PDF COLLECTION
                      |
                      v
               RESEARCH LIBRARY
             Document Organization
                      |
                      v
              PAPER INTELLIGENCE
           Understand Individual Studies
                      |
                      v
             COMPARATIVE ANALYSIS
             Connect Multiple Studies
                      |
                      v
             RESEARCH GAP EXPLORER
            Explore Research Frontiers
                      |
                      v
             POTENTIAL RESEARCH
                 OPPORTUNITIES
```

<div align="center">

**COLLECT → ANALYZE → UNDERSTAND → COMPARE → DISCOVER**

</div>

---

## Technology Stack

| Technology | Application |
|---|---|
| Python | Core application logic and backend processing |
| Streamlit | Interactive web application |
| Google Gemini API | AI-powered academic analysis and synthesis |
| PyMuPDF | Academic PDF text extraction |
| Pandas | Research data processing and structured analysis |
| Plotly | Interactive research visualizations |
| HTML & CSS | Interface components and styling |
| JSON | Structured analysis and research data storage |

---

## Project Architecture

```text
ResearchLens-AI/
│
├── app.py
│
├── pages/
│   ├── 1_Research_Library.py
│   ├── 2_Paper_Intelligence.py
│   ├── 3_Comparative_Analysis.py
│   └── 4_Research_Gap_Explorer.py
│
├── services/
│   ├── ai_engine.py
│   ├── auth.py
│   ├── pdf_processor.py
│   └── storage.py
│
├── ui/
│   ├── assets.py
│   ├── components.py
│   └── theme.py
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/maham-mehboob-butt/ResearchLens-AI.git

cd ResearchLens-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

On macOS or Linux:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API

Obtain an API key through [Google AI Studio](https://aistudio.google.com/apikey).

Create a `.env` file in the project root:

```env
GEMINI_API_KEY="your_gemini_api_key_here"
```

Ensure that `.env` is included in `.gitignore`.

Never commit API credentials to GitHub.

### 5. Launch the application

```bash
streamlit run app.py
```

The application will open in your local browser.

---

## Deployment

ResearchLens AI is deployed through Streamlit Community Cloud.

**Live Application:**

https://researchlensai-scholar.streamlit.app/

To deploy your own instance:

1. Push the project repository to GitHub.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub repository.
4. Select `app.py` as the application entry point.
5. Configure the required API key through application Secrets.
6. Deploy the application.

Example Streamlit Secrets configuration:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```

---

## Responsible AI & Academic Integrity

ResearchLens AI is designed to support academic learning and research, not replace scholarly judgment.

The platform follows several important principles:

- AI-generated interpretations should be reviewed by researchers.
- Extracted findings and page references should be verified against original publications.
- Research gaps represent potential opportunities, not scientifically established discoveries.
- Differences between studies should not automatically be interpreted as empirical contradictions.
- Observational and cross-sectional research designs should not be presented as establishing causality.
- The quality of comparative synthesis depends on the completeness and reliability of the uploaded literature.
- Researchers remain responsible for validating evidence, interpretations, and academic conclusions.

**ResearchLens AI is a research assistance platform, not a substitute for critical thinking or independent academic investigation.**

---

## Project Vision

To make academic research more connected, transparent, and accessible by transforming scholarly literature into structured, evidence-oriented, and actionable research intelligence.

ResearchLens AI aims to help students move beyond reading individual research papers towards understanding how academic knowledge develops across multiple studies.

---

## Future Development

Potential future directions include:

- Expanded academic literature discovery and integration.
- More advanced research topic and citation relationship mapping.
- Enhanced evidence verification and source tracing.
- Research question refinement and development.
- Exportable literature review workspaces.
- Improved multi-paper knowledge exploration.

---

<div align="center">

# ResearchLens AI

### From Research Papers to Research Intelligence.

**Read deeper. Every claim sourced.**

*Built to make academic research more understandable, connected, and meaningful.*

</div>
