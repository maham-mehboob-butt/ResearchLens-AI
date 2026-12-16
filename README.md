<div align="center">

# ResearchLens AI

### Read deeper. Every claim sourced.

**An AI-powered academic research intelligence platform.**

Transform scholarly PDFs into structured research intelligence, evidence-grounded insights, comparative analysis, and potential research opportunities.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Visit%20Platform-10B981?style=for-the-badge)](https://researchlens-scholar.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Application-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Google Gemini](https://img.shields.io/badge/AI-Google%20Gemini-8E75B2?style=for-the-badge)](https://ai.google.dev/)

</div>

---

## Overview

ResearchLens AI is an academic research intelligence workspace designed to help students, researchers, and academics understand relationships between scholarly publications.

Traditional literature reviews require researchers to manually read, organize, compare, and synthesize information across multiple academic papers.

ResearchLens AI brings these activities into one integrated platform.

It uses AI-powered document analysis to extract research information, compare multiple studies, identify methodological differences, explore contradictions, and suggest potential research opportunities.

The platform aims to move academic research beyond isolated paper summaries towards interconnected research intelligence.

---

## The Problem

Researchers frequently encounter several challenges when conducting literature reviews:

- Time-consuming extraction of information from academic publications.
- Difficulty identifying relationships between multiple studies.
- Challenges comparing research methodologies and empirical findings.
- Limited visibility into contradictions and methodological limitations.
- Difficulty translating literature findings into meaningful research questions.

ResearchLens AI addresses these challenges through an integrated research analysis workflow.

---

## Core Features

### 01. Research Command Center

A centralized workspace providing an overview of the research collection.

- Research document statistics.
- Indexed page and word counts.
- Analysis coverage indicators.
- Research collection visualization.
- Centralized navigation across research modules.

### 02. Research Library

A document management and academic PDF processing environment.

- Multiple academic PDF uploads.
- Page-by-page text extraction using PyMuPDF.
- Document metadata extraction.
- Duplicate document detection.
- Research document search and filtering.
- Page-level document inspection.

### 03. Paper Intelligence

Transforms individual academic publications into structured research dossiers.

Extracts and organizes:

- Research problems and questions.
- Research objectives.
- Methodological approaches.
- Sample characteristics and datasets.
- Key empirical findings.
- Scholarly contributions.
- Research limitations.
- Future research directions.
- Relevant terminology and supporting evidence.
- Ask This Manuscript (Page-Grounded Q&A)

**Evidence-oriented analysis:** Extracted insights can be associated with relevant document pages and source passages for researcher verification.

### 04. Comparative Analysis

Examines relationships across multiple academic publications.

- Multi-paper comparison.
- Shared research themes.
- Agreements and contradictions.
- Methodological comparisons.
- Differences in empirical findings.
- Cross-study synthesis matrices.
- Comparative research visualizations.
- Data export capabilities.

### 05. Research Gap Explorer

Explores potential research opportunities across an academic collection.

- Underexplored research themes.
- Recurring methodological limitations.
- Contradictory findings.
- Potential research opportunities.
- Suggested research questions.
- Supporting literature references.
- Research topic visualizations.
- Exportable research insights.

---

## What Makes ResearchLens AI Innovative?

ResearchLens AI focuses on connecting academic studies rather than treating each publication as an isolated document.

Its central innovation is an integrated workflow combining three research intelligence capabilities:

**1. Evidence-Grounded Intelligence**

Connects extracted research insights to source documents, page references, and relevant passages to support verification.

**2. Cross-Study Comparative Intelligence**

Examines multiple publications to identify common findings, methodological differences, agreements, and contradictions.

**3. Research Frontier Exploration**

Uses patterns, limitations, and findings across the available literature to suggest potential research opportunities and research questions.

### The Research Intelligence Workflow

```text
       ACADEMIC PDF COLLECTION
                 |
                 v
          RESEARCH LIBRARY
                 |
                 v
         PAPER INTELLIGENCE
                 |
                 v
       COMPARATIVE ANALYSIS
                 |
                 v
       RESEARCH GAP EXPLORER
                 |
                 v
       POTENTIAL RESEARCH
          OPPORTUNITIES
```

**Collect → Analyze → Compare → Explore**

---

## Technology Stack

| Technology | Application |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive web application |
| Google Gemini API | AI-powered research synthesis |
| PyMuPDF | Academic PDF text extraction |
| Pandas | Research data processing |
| Plotly | Interactive visualizations |
| HTML & CSS | Interface components and styling |
| JSON | Structured research data storage |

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

Obtain an API key from [Google AI Studio](https://aistudio.google.com/apikey).

Create a `.env` file in the project root:

```env
GEMINI_API_KEY="your_gemini_api_key_here"
```

Never upload your API key or `.env` file to GitHub.

### 5. Launch ResearchLens AI

```bash
streamlit run app.py
```

The application will open in your local browser.

---

## Deployment

ResearchLens AI is deployed using Streamlit Community Cloud.

**Live Application:**

https://researchlens-scholar.streamlit.app/

To deploy your own version:

1. Push the project repository to GitHub.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub repository.
4. Select `app.py` as the application entry point.
5. Configure the required API key under application Secrets.

Example Streamlit Secrets configuration:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```

---

## Responsible AI & Research Integrity

ResearchLens AI is designed to support academic research, not replace scholarly judgment.

- AI-generated interpretations require researcher review.
- Suggested research gaps represent potential opportunities, not scientifically established discoveries.
- Extracted quotations and page references should be checked against original publications.
- Comparative conclusions depend on the quality and completeness of the uploaded documents.
- Researchers remain responsible for validating evidence and academic conclusions.

---

## Project Vision

To make academic research more connected, transparent, and accessible by transforming scholarly literature into structured and actionable research intelligence.

---

<div align="center">

### ResearchLens AI

**From Research Papers to Research Intelligence.**

*Read deeper. Every claim sourced.*

</div>
