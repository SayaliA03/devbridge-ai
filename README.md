# DevBridge AI

**Cross-Lingual Engineering Intelligence & Spec-to-PR Consistency Platform for Japan ↔ Global IT Teams**

🌐 **Live Website:** [https://devbridge-ai.onrender.com/](https://devbridge-ai.onrender.com/) · **API Docs:** [https://devbridge-ai.onrender.com/docs](https://devbridge-ai.onrender.com/docs)

![Live Demo](https://img.shields.io/badge/Live%20Demo-Render-10b981?style=flat-square&logo=render&logoColor=white)
![CI Status](https://img.shields.io/badge/CI-GitHub%20Actions-2563eb?style=flat-square&logo=githubactions&logoColor=white)
![Frontend](https://img.shields.io/badge/Frontend-Next.js%2014%20%7C%20TypeScript-0f172a?style=flat-square&logo=nextdotjs)
![Backend](https://img.shields.io/badge/Backend-FastAPI%20%7C%20Python%203.11-059669?style=flat-square&logo=fastapi)
![ML](https://img.shields.io/badge/ML-scikit--learn%20%7C%20TF--IDF-f59e0b?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-6366f1?style=flat-square)

---

## Why DevBridge AI?

Globalizing Japanese IT organizations (product firms, SaaS startups, and enterprise SIers) increasingly pair **Japanese product stakeholders** with **English-speaking engineering teams**. Standard machine translation often misses:

- **Polite Japanese business nuance (*Keigo*):** e.g., `少し対応が難しいかもしれません` (*"might be slightly difficult"*) often masks a **high-risk blocker**, not a minor comment.
- **Domain-specific engineering terminology:** e.g., `排他制御` (concurrency lock), `二重送信` (duplicate submission), `切り戻し` (rollback), `工数` (engineering effort).
- **Spec-to-code drift:** Pull Requests pass syntax review while silently missing critical acceptance criteria or introducing out-of-scope edits.
- **Sprint spillover risk:** Cross-lingual ambiguity, reviewer bottlenecks, and high PR churn cause avoidable delays across time zones.

**DevBridge AI** provides an **English-first web workspace** that turns bilingual engineering noise into clear briefs, verified Pull Request coverage, semantic cross-lingual search, and explainable ML delay predictions.

---

## Key Features

| Module | What It Does | Core AI / Data Science |
|---|---|---|
| **Ticket Intelligence Workbench** | Converts JP/EN tickets into structured English engineering briefs, detects hidden *Keigo* urgency signals, extracts acceptance criteria, and flags cross-lingual duplicates. | Hybrid NLP + Keigo Signal Scoring + Glossary Expansion + Optional Gemini 2.0 Flash API |
| **Spec-to-PR Consistency Checker** | Compares requirement checklists against unified git diffs (paste or fetch **live public GitHub PR URLs**) and labels each item **Covered / Partial / Missing** with code evidence + out-of-scope change flags. | Requirement Parsing + Unified Diff Analysis + Code-Concept Bridge |
| **Sprint Delay Risk Simulator (ML)** | Predicts ticket delay probability (`0–100%`), explains top risk drivers per ticket, and offers interactive **What-If sliders** to test mitigations before sprint commitment. | scikit-learn (`LogisticRegression`, `RandomForest`, `GradientBoosting`) + Perturbation Attribution |
| **Cross-Lingual Semantic Search** | Queries Japanese tickets, English PR checks, and IT glossary entries in one English search bar with automatic glossary query expansion. | Hybrid TF-IDF N-gram Vectorization + Cosine Similarity + Glossary Bridge |
| **IT Glossary & ML Evaluation** | Full CRUD for company JP↔EN IT terminology plus live model benchmark metrics (`ROC-AUC`, `F1`, `Precision`, `Recall`, `Recall@3`, `MRR`) and 1-click retraining. | Stratified 80/20 Evaluation + Baseline vs Hybrid Retrieval Benchmark |

---

## System Architecture

```mermaid
flowchart LR
    UI["Next.js 14 + Tailwind UI\n(English Dashboard)"] -->|REST / JSON| API["FastAPI Backend"]
    API --> NLP["NLP & Keigo Nuance Engine\n(Optional Gemini API)"]
    API --> PR["Spec-to-PR Diff Verifier\n(+ GitHub REST API)"]
    API --> SEM["Cross-Lingual Semantic Engine\n(TF-IDF + Glossary Bridge)"]
    API --> ML["Sprint Delay Risk ML\n(scikit-learn + Attribution)"]
    NLP --> DB[("SQLite Database\n(tickets, pr_checks, glossary)")]
    PR --> DB
    SEM --> DB
    ML --> ART["Model Artifacts\n(.joblib + evaluation JSON)"]
```

---

## Project Structure

```text
devbridge-ai/
├── .github/workflows/ci.yml        # Automated pytest + Next.js build CI
├── docker-compose.yml              # One-command full-stack boot
├── .env.example                    # Optional API keys & URL config
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py                 # FastAPI entrypoint + auto-seeding
│   │   ├── config.py               # Environment config
│   │   ├── db.py                   # SQLite schema & connection helper
│   │   ├── schemas.py              # Pydantic v2 contracts
│   │   ├── routes/                 # Modular REST routers
│   │   └── services/               # NLP, PR checker, semantic, ML, GitHub
│   ├── ml/train_and_evaluate.py    # Standalone ML training & benchmark CLI
│   └── tests/test_api.py           # Automated API & ML pytest suite
└── frontend/
    ├── Dockerfile
    ├── package.json
    └── src/
        ├── app/                    # 6 App Router pages (English UI)
        ├── components/             # Sidebar, TopBar, Badge, MetricCard
        └── lib/                    # Typed API client & TS interfaces
```

---

## Quick Start (Zero API Keys Required!)

DevBridge AI runs **100% locally out of the box** — on first startup it automatically trains the scikit-learn models, persists evaluation metrics, and seeds an authentic **Japan–India IT demo workspace** (12 bilingual tickets, 4 Spec-to-PR checks, and 24 JP↔EN engineering glossary terms).

### Option 1: Single-Command Full App (Fastest — Local & Render Ready!)
FastAPI serves both the **REST API** (`/api/*`) and the **complete English Web Dashboard** (`/`) from a single server:
```bash
cd backend
py -3.12 -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
- **Live Dashboard:** http://localhost:8000  
- **Swagger API Docs:** http://localhost:8000/docs

### Option 2: Deploy Free Live Link on Render (`render.yaml` included)
1. Push this repository to GitHub.
2. Go to [render.com](https://render.com) → **New +** → **Blueprint** (or **Web Service**).
3. Select your `devbridge-ai` repository — Render auto-detects `render.yaml` (Python 3.12, `rootDir: backend`, builds & trains ML models automatically).
4. Click **Apply / Deploy** → your public live URL (e.g., `https://devbridge-ai.onrender.com/`) is ready in ~2 minutes!

### Option 3: Docker Compose (with standalone Next.js frontend)
```bash
cp .env.example .env
docker compose up --build
```
- **Next.js Dashboard:** http://localhost:3000  
- **Unified FastAPI App & Docs:** http://localhost:8000 / http://localhost:8000/docs

---

## Optional Enhancements (`.env`)

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Enables Gemini 2.0 Flash enrichment for Japanese ticket English briefs (automatically falls back to local hybrid NLP if unset). |
| `GITHUB_TOKEN` | Raises GitHub API rate limits and enables fetching private PR diffs in **Spec-to-PR Checker**. |
| `NEXT_PUBLIC_API_URL` | Backend base URL used by the Next.js frontend (default: `http://localhost:8000`). |

---

## Testing & Verification

```bash
# Backend API, NLP, PR checker, and ML tests
cd backend
pytest -v

# Frontend production type-check & build
cd frontend
npm run build
```

---

## Example Demo Walkthrough (Great for Presentations!)

1. Open **Ticket Workbench** → click **Load Polite Keigo Sample** → click **Extract Brief & Nuance**.
   - Watch DevBridge AI detect indirect urgency (`少し対応が難しいかもしれません`, `ご検討いただけますと幸いです`), map terms (`二重送信` → `duplicate submission`, `排他制御` → `concurrency lock`), and flag **DB-102** as a cross-lingual duplicate.
2. Open **Spec-to-PR Checker** → run verification on the sample PR diff (or paste any live public GitHub PR URL!).
   - See covered criteria, missing **audit logging** / **retry timeout tests**, and an out-of-scope **WINTER26 promo banner** warning.
3. Open **Sprint Risk ML** → click a high-risk ticket → adjust **Reviewer Load** and **Story Points** sliders → click **Simulate Updated Risk** to see delay probability drop live.
4. Open **Glossary & Eval → ML Evaluation** to inspect **LogisticRegression vs RandomForest vs GradientBoosting** metrics and **Baseline vs DevBridge Hybrid** retrieval scores (`Recall@3` and `MRR`).

---

## Production Roadmap
- Swap SQLite with **PostgreSQL + `pgvector`** and **BAAI/bge-m3** / **intfloat/multilingual-e5-base** dense embeddings.
- Add **GitHub Webhook + Jira REST API** auto-sync for real-time PR merge gates.
- Fine-tune a lightweight Japanese–English IT nuance classifier on real enterprise post-mortems.

---

## License
Released under the [MIT License](LICENSE).
