# AXIOM

### Context-Aware Scientific Contradiction Discovery Engine

AXIOM is an AI-powered research intelligence platform designed to identify potential contradictions, supporting evidence, methodological differences, and research gaps across scientific literature.

## Problem Statement

Scientific literature is growing rapidly, making it increasingly difficult for researchers to manually identify conflicting findings across publications. Conventional semantic search retrieves related information but does not necessarily distinguish contradictory findings from differences in experimental context.

AXIOM addresses this problem through semantic similarity, contextual reasoning, and source-grounded scientific claim extraction.

## Key Features

- Multi-document scientific PDF processing
- Structured scientific claim extraction
- Semantic similarity using Sentence Transformers
- Context-aware contradiction classification
- Source quotation verification and page references
- Interactive scientific knowledge graphs
- Research gap identification
- Downloadable JSON and CSV reports
- Classification benchmarking

## System Architecture

```mermaid
flowchart TD
    A[Research PDFs] --> B[PDF Processing]
    B --> C[Scientific Claim Extraction]
    C --> D[Evidence Verification]
    D --> E[Semantic Embeddings]
    E --> F[Cross-Paper Claim Matching]
    F --> G[Contextual Reasoning Engine]
    G --> H[Relationship Classification]
    H --> I[Knowledge Graph]
    H --> J[Research Dashboard]
    H --> K[Exportable Reports]
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| PDF Processing | PyMuPDF |
| Language Model | Google Gemini |
| Embedding Model | all-MiniLM-L6-v2 |
| Semantic Matching | Cosine Similarity |
| Graph Visualization | PyVis |
| Data Visualization | Plotly |
| Data Processing | Pandas, NumPy |
| Evaluation | Scikit-learn |

## Relationship Classification

AXIOM classifies scientific claim pairs into five categories:

- POTENTIAL_CONTRADICTION
- CONTEXTUAL_DIFFERENCE
- SUPPORTING
- INSUFFICIENT_EVIDENCE
- UNRELATED

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/AXIOM.git
cd AXIOM
```

Create a Python 3.11 virtual environment and install dependencies:

```bash
python -m venv venv
pip install -r requirements.txt
```

Activate the virtual environment before installing dependencies.

Create a `.env` file containing:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Launch the application:

```bash
python -m streamlit run app.py
```

## Evaluation

The classification engine includes a synthetic benchmark covering all