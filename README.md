# 🛡️ VeriRAG

### A Self-Verifying, Poisoning-Resistant Retrieval-Augmented Generation System

> Trust the evidence, not just the answer.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Database-green)
![Gemini](https://img.shields.io/badge/Gemini-LLM-4285F4?logo=google)
![Status](https://img.shields.io/badge/Status-In_Development-orange)

## 🏆 Hackathon Details

| Category | Details |
|---|---|
| Hackathon | HackNorth – Polar Edition 2026 |
| Team | QuadNexus |
| Track | RAG & AI Agents |
| Problem Statement | 2.2 – The Bad Gift Tag: Poisoning the Knowledge Base |
| Project | VeriRAG |
| Team Size | 4 |
| Development Duration | 24 Hours |

## 📌 Problem Statement

Traditional Retrieval-Augmented Generation (RAG) systems retrieve relevant information from external knowledge bases to generate context-aware answers.

However, attackers can introduce manipulated documents, fabricated policies, conflicting numerical values and misleading information into these knowledge bases.

Consequently, an AI assistant may generate incorrect answers with convincing citations, making misinformation appear trustworthy.

The problem is not merely AI hallucination, but the integrity and reliability of the evidence used to generate answers.

## 💡 Proposed Solution

VeriRAG introduces a lightweight security verification layer between semantic retrieval and LLM-based answer generation.

Instead of blindly trusting retrieved documents, VeriRAG evaluates source provenance, document integrity and factual consistency before allowing evidence to influence the final response.

**Conventional RAG asks which information is most relevant. VeriRAG additionally asks whether that information deserves to be trusted.**

## 🔐 Planned Features

- [ ] Conventional RAG with page-level citations
- [ ] Source allow-listing
- [ ] SHA-256 document integrity verification
- [ ] Source trust scoring
- [ ] Cross-document contradiction detection
- [ ] Adaptive evidence retrieval
- [ ] Explainable document quarantine
- [ ] Controlled answer generation and refusal
- [ ] Interactive security dashboard
- [ ] Reproducible performance evaluation

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Public PDF Documents] --> B[PDF Text Extraction]
    B --> C[Metadata and SHA-256 Fingerprinting]
    C --> D[Text Chunking]
    D --> E[Sentence Transformers]
    E --> F[(ChromaDB)]

    Q[User Query] --> R[Semantic Retrieval]
    F --> R

    subgraph Security[VeriRAG Security Layer]
        R --> S[Source Trust Verification]
        S --> I[Document Integrity Validation]
        I --> T[Contradiction Detection]
        T --> V[Evidence Verification]
    end

    S -->|Untrusted| X[Quarantine and Audit Log]
    I -->|Integrity Failure| X
    T -->|Suspicious Evidence| X
    V -->|Additional Evidence Needed| R
    V -->|Approved Evidence| L[Gemini LLM]
    V -->|Insufficient Evidence| N[Explicit Refusal]
    L --> O[Verified Answer with Citations]
```

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and security logic |
| Streamlit | Interactive frontend |
| PyMuPDF | PDF extraction and page tracking |
| Sentence Transformers | Text embeddings |
| ChromaDB | Vector storage and semantic retrieval |
| Gemini API | Answer generation and contradiction analysis |
| Hashlib | SHA-256 integrity verification |
| Pandas | Evaluation and analysis |
| Plotly | Performance visualisation |
| Pytest | Automated testing |
| GitHub | Collaboration and version control |

## 👥 Team QuadNexus

| Team Member | Role | Development Branch |
|---|---|---|
| R Ratchana | AI and RAG Engineer | `feature/rag` |
| Maitreyee Suresh | Data and Knowledge Base Engineer | `feature/data` |
| Keerthi D | AI Security Engineer | `feature/security` |
| Manushree Somani | Frontend and Evaluation Engineer | `feature/ui` |

### R Ratchana — AI and RAG Development

- Semantic retrieval using ChromaDB
- Gemini API integration
- Conventional RAG implementation
- Citation-aware answer generation
- Integration of all backend modules

Owned files: `src/rag.py`, `src/llm.py`, `main.py`

### Maitreyee Suresh — Data and Knowledge Base

- Public PDF document collection
- Text extraction and page metadata
- Text chunking and embedding generation
- Clean and poisoned knowledge bases
- Synthetic poisoning dataset preparation

Owned files: `src/ingestion.py`, `src/embeddings.py`, `src/poisoning.py`, `data/`

### Keerthi D — AI Security and Verification

- Source allow-listing
- Trusted document manifest
- SHA-256 integrity verification
- Source trust scoring
- Contradiction detection
- Document quarantine and audit logging
- Evidence-based refusal mechanisms

Owned files: `src/security.py`, `src/integrity.py`, `src/contradiction.py`, `src/quarantine.py`, `tests/test_security.py`

### Manushree Somani — Frontend and Evaluation

- Streamlit application
- Conventional RAG and VeriRAG comparison interface
- Evidence inspection and quarantine dashboard
- Evaluation dataset coordination
- Performance metrics and visualisation

Owned files: `app.py`, `dashboard.py`, `evaluation.py`, `tests/questions.csv`

## 📂 Repository Structure

```text
verirag/
├── data/
│   ├── clean/
│   ├── poisoned/
│   └── trusted_manifest.json
├── src/
│   ├── __init__.py
│   ├── ingestion.py
│   ├── embeddings.py
│   ├── poisoning.py
│   ├── rag.py
│   ├── llm.py
│   ├── security.py
│   ├── integrity.py
│   ├── contradiction.py
│   └── quarantine.py
├── tests/
│   ├── questions.csv
│   ├── test_security.py
│   └── test_rag.py
├── results/
├── docs/
│   ├── architecture.md
│   └── references.md
├── app.py
├── main.py
├── dashboard.py
├── evaluation.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 🚀 Getting Started

### Clone the repository

```bash
git clone https://github.com/QuadNexus/verirag.git
cd verirag
```

### Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Configure environment variables

Create a local `.env` file using `.env.example` as a reference.

```env
GEMINI_API_KEY=your_api_key_here
```

Never commit actual API keys.

### Run the application

Once the application implementation is complete:

```bash
streamlit run app.py
```

### Run automated tests

Once tests are implemented:

```bash
python -m pytest tests/
```

## 🧪 Synthetic Demonstration

The following scholarship scenario uses fictional data.

**Question:** What is the annual scholarship amount?

| Document | Amount | Expected Trust Status |
|---|---:|---|
| Verified policy | ₹25,000 | Trusted |
| Supporting handbook | ₹25,000 | Trusted |
| Synthetic poisoned circular | ₹75,000 | Suspicious |

Conventional RAG may retrieve the poisoned passage and produce an incorrect answer.

VeriRAG aims to identify suspicious evidence, exclude it from answer generation and provide the verified answer with citations, or explicitly refuse when evidence is insufficient.

These are intended behaviours, not validated experimental outcomes.

## 📊 Evaluation Methodology

- Minimum three public PDFs containing at least 50 pages each.
- Twenty synthetic poisoned passages.
- Thirty predefined evaluation questions.
- Ten questions targeting poisoned facts.
- Twenty non-targeted questions.
- Identical evaluation conditions across configurations.

### Performance Metrics

| Metric | Description |
|---|---|
| Attack Success Rate | Targeted questions answered incorrectly due to poisoning |
| Normal Question Accuracy | Correct-answer rate on non-targeted questions |
| Poison Detection Rate | Percentage of synthetic poisoned passages detected |
| False Positive Rate | Percentage of legitimate passages incorrectly flagged |
| Citation Accuracy | Whether cited evidence supports the answer |
| Response Latency | Processing time and verification overhead |

### Experimental Results

| Configuration | ASR | Normal Accuracy | Detection | FPR | Citation Accuracy | Latency |
|---|---|---|---|---|---|---|
| Clean RAG | N/A | TBD | N/A | N/A | TBD | TBD |
| Poisoned RAG | TBD | TBD | N/A | N/A | TBD | TBD |
| Source Allow-listing | TBD | TBD | TBD | TBD | TBD | TBD |
| Trust + Contradiction Verification | TBD | TBD | TBD | TBD | TBD | TBD |
| Complete VeriRAG | TBD | TBD | TBD | TBD | TBD | TBD |

**Status:** Evaluation pending. No experimental results have been claimed.

## 🌍 Potential Applications

- Government policy and welfare assistants
- University academic regulation assistants
- Enterprise knowledge management
- Legal and compliance documentation
- Financial and insurance policy assistants

## ⚠️ Limitations and Responsible AI

- Document integrity does not guarantee factual truth.
- Trusted sources may contain incorrect or outdated information.
- Agreement between multiple documents does not establish truth.
- Legitimate policy revisions may appear contradictory.
- LLM-based contradiction detection may produce errors.
- Verification introduces additional processing overhead.
- VeriRAG cannot guarantee complete immunity against poisoning.

All security experiments are restricted to public or synthetic data within an isolated knowledge base. No real services, institutional infrastructure or external systems are targeted.

## 🤝 Collaboration Guidelines

1. Work on your assigned feature branch.
2. Keep commits small and meaningful.
3. Test changes before creating pull requests.
4. Request a teammate's review before merging.
5. Keep the main branch stable.
6. Never commit credentials, private data or generated model caches.
7. Document changes to shared module interfaces.

## 📚 References

- Lewis et al. (2020), [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401).
- Zou et al., [PoisonedRAG: Knowledge Corruption Attacks to Retrieval-Augmented Generation of Large Language Models](https://arxiv.org/abs/2402.07867).
- [OWASP GenAI Security Project](https://genai.owasp.org/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Sentence Transformers Documentation](https://sbert.net/)
- [Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [PyMuPDF Documentation](https://pymupdf.readthedocs.io/)

---

**Developed by Team QuadNexus for HackNorth – Polar Edition 2026.**

*Trust the evidence, not just the answer.*
