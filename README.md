<div align="center">

# 🕸️ TraceNetX

### Explainable Mule-Account Detection & Money-Trail Investigation

*From the first-hop mule a victim names — to the collector no victim ever paid.*

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Neo4j](https://img.shields.io/badge/Neo4j-5-008CC1?logo=neo4j&logoColor=white)](https://neo4j.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![XGBoost](https://img.shields.io/badge/XGBoost-LightGBM-EC6B23)](https://xgboost.ai/)
[![SHAP](https://img.shields.io/badge/Explainability-SHAP-8A2BE2)](https://shap.readthedocs.io/)
[![Relate](https://img.shields.io/badge/Relate-single--file%20graph-00A6A6)](#-how-it-uses-relate)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)](backend/Dockerfile)
[![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)](backend/tests/test_core.py)

**[🔴 Live Demo](https://tracenetx-ten.vercel.app)** · **[📄 Research Paper](docs/ShieldNetX_TraceNetX_Research_Paper.docx)** · **[📐 Architecture PDF](docs/tracenetx.pdf)** · **[🎬 3-Minute Demo Script](DEMO.md)**

**Built solo by Shravan Khanal · Sri Sairam Engineering College, Chennai**
RedShield 25-Hour Hackathon — 🥈 Runner-up (v1) · Bank of India CyberShield 2026 dataset validated

</div>

---

## 🔗 How it uses Relate

**TraceNetX Case File: trace fraud to the dealer.** Pick an account and get its complaints, the money trails to the dealer, linked victims, shared IPs and past investigator notes.

**Use case:** one complaint names one first-hop mule. What matters is the relationships behind it: who paid whom, in what time order, which other victims' accounts feed the same dealer, and what was already noted about any account on the way.

**Mode: single file** (`data/tracenetx.rl`).

**Why this mode:** a single file keeps the whole case graph portable. Judges can clone the repo and inspect the money trail without running a database server, and an investigator can hand over a case as one file.

**What the graph models:**

- `(:Account {id, role})-[:TRANSFER {amount, at, channel}]->(:Account)`
- `(:Victim)-[:FILED]->(:Complaint)-[:NAMES]->(:Account)`
- `(:Account)-[:USED]->(:IP)`
- `(:Note {text, at})-[:ABOUT]->(:Account)`: investigator memory, recalled in every case whose trails pass through that account

Roles are derived from graph structure (`backend/roles.py`), never from account names. All data is synthetic.

**Setup and run** (Case File only, no Neo4j needed; from the repo root, Python 3):

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install relate-db==1.5.0 pandas fastapi python-multipart
python backend/case_file.py ACC_4521          # print a case from the committed store
python backend/case_file.py --build           # optional: rebuild the store (drops saved notes)
```

In the full app (below), click an account, then **Open Case File**, or visit `http://localhost:8001/case/ACC_4521`.

**Where the data lives:** `data/tracenetx.rl`, built from `backend/transactions.csv` and `backend/complaints.csv`. The code is in `backend/case_file.py`. The Case File uses this demo data and does not follow datasets uploaded in the app. The older Spider Map and graph views still use Neo4j.

---

## Table of Contents

0. [🔗 How it uses Relate](#-how-it-uses-relate)
1. [The Problem](#1-the-problem)
2. [The Solution](#2-the-solution)
3. [Key Capabilities](#3-key-capabilities)
4. [System Architecture](#4-system-architecture)
5. [Detection Pipeline](#5-detection-pipeline)
6. [Machine Learning Engine](#6-machine-learning-engine)
7. [Graph Intelligence](#7-graph-intelligence)
8. [Money-Trail Tracing](#8-money-trail-tracing)
9. [Graduated Response & Evidence Packages](#9-graduated-response--evidence-packages)
10. [Evaluation & Evidence](#10-evaluation--evidence)
11. [Quick Start](#11-quick-start)
12. [API Reference](#12-api-reference)
13. [Bring Your Own Dataset](#13-bring-your-own-dataset)
14. [Frontend](#14-frontend)
15. [Project Structure](#15-project-structure)
16. [Configuration](#16-configuration)
17. [Deployment](#17-deployment)
18. [Testing](#18-testing)
19. [Design Principles](#19-design-principles)
20. [Limitations & Honest Disclosure](#20-limitations--honest-disclosure)
21. [Roadmap](#21-roadmap)
22. [Author](#22-author)

---

## 1. The Problem

Money-mule networks are the plumbing of Indian cyber-fraud. Victims pay a *first-hop* mule; funds are split, layered through shells and hawala brokers, and settle with a **dealer/collector who never appears in a single complaint**.

Banks today rely on **fixed threshold rules** (single-transfer cap, daily count, daily sum). Criminals structure transfers just under the cap; honest traders, crowdfunds and payment aggregators trip the rules constantly.

> On our held-out benchmark, tuned threshold rules rank mules barely better than chance — **AUROC ≈ 0.6**.

Investigators drown in false positives while the real kingpin stays invisible.

## 2. The Solution

TraceNetX turns raw transactions and cybercrime complaints into **ranked, explainable investigative leads**:

| Stage | What happens |
|---|---|
| **Detect** | Ensemble ML scores every account from behaviour and graph structure |
| **Explain** | Per-account SHAP reasons — nothing is a black box |
| **Trace** | Victim money is followed forward in time, amount-proportionally, through the network |
| **Correlate** | Complaints ↔ accounts ↔ incident clusters, with a funds-consistency check |
| **Prioritise** | One ranked lead list with every sub-score visible (ML · complaints · baseline) |
| **Hand off** | Printable incident report and court-ready evidence package |

## 3. Key Capabilities

| Capability | Detail | Module |
|---|---|---|
| **Transaction analytics** | Velocity, structuring-under-cap, pass-through latency, robust deviation from each account's *own* baseline | `features.py`, `baseline.py` |
| **Ensemble ML + SHAP** | XGBoost + LightGBM + Random Forest + Isolation Forest, per-account SHAP reasons | `ml_pipeline.py` |
| **Structural role detection** | Dealer, hawala broker, shell company, recruiter, crypto gateway — from graph *shape only* | `roles.py`, `graph_intelligence.py` |
| **Dealer detection** | Finds the collector no victim paid, via convergence of traced victim money | `trail.py`, `graph_intelligence.py` |
| **Complaint correlation** | NCRP-style complaints → incident clusters (shared phone / convergence) | `complaints.py` |
| **Temporal analysis** | Dormant reactivation, delayed layering, velocity spikes, smurfing, rapid forwarding | `lstm_temporal.py`, `timeline.py` |
| **Spider Map** | Force-directed D3 graph of the live network | `SpiderMap.js` |
| **Geospatial intelligence** | City-level fraud hotspots and inter-city money flows | `geospatial.py`, `CityMap.js` |
| **Digital-arrest scam shield** | Detects scam escalation stage from transcripts *before* the payment stage | `scam_detection.py` |
| **Statement-of-account scoring** | Label-free, explainable ranking of bank statement holders | `soa_*.py` |
| **Data-adaptive** | Upload a dataset → map, ML, temporal views, dashboard and city view all re-compute | `dataset_manager.py` |
| **Case File (Relate)** | Per-account complaints, money trail to the dealer, linked victims and persistent investigator notes from a single-file graph | `case_file.py`, `data/tracenetx.rl` |
| **Graceful degradation** | No Neo4j? Everything except graph-database views still works | `main.py` |

## 4. System Architecture

```mermaid
flowchart LR
    subgraph IN["📥 Inputs"]
        TX[(transactions.csv)]
        CP[(complaints.csv)]
        UP[Uploaded dataset]
        SOA[Bank statements<br/>SOA files]
    end

    subgraph CORE["⚙️ FastAPI Backend  ·  :8001"]
        DM[dataset_manager]
        FE[features.py<br/>baseline.py]
        ML[ml_pipeline.py<br/>XGB · LGBM · RF · IsoForest · SHAP]
        TR[trail.py<br/>time-ordered taint]
        CO[complaints.py<br/>correlation]
        GI[graph_intelligence.py<br/>roles.py]
        TE[lstm_temporal.py<br/>timeline.py]
        GEO[geospatial.py]
        SC[scam_detection.py]
        INV[investigation.py<br/>priority leads]
        RE[response_engine.py<br/>report.py]
    end

    N4J[(Neo4j 5<br/>bolt :7687)]

    subgraph UI["🖥️ React 19 Frontend  ·  :3002"]
        D[Dashboard]
        S[Spider Map]
        I[Investigation]
        T[Timeline]
        C[City / Hotspots]
        SS[ScamShield]
    end

    TX --> DM
    UP --> DM
    CP --> CO
    SOA --> SOAP[soa_loader → soa_score]
    DM --> FE --> ML
    DM --> N4J
    N4J --> GI
    DM --> TR --> CO
    DM --> TE
    DM --> GEO
    ML --> INV
    CO --> INV
    TR --> INV
    GI --> INV
    INV --> RE
    CORE <-->|REST / JSON| UI
```

**Layering**

| Layer | Technology | Responsibility |
|---|---|---|
| Presentation | React 19, D3, Recharts, Axios | Investigator workflow, Bloomberg-terminal aesthetic |
| API | FastAPI + Uvicorn, Pydantic v2 | Typed REST, CORS, health reporting |
| Intelligence | scikit-learn, XGBoost, LightGBM, SHAP, imbalanced-learn | Scoring, explanation, calibration |
| Graph | Neo4j 5 (Bolt) | Spider Map, role & path queries |
| Data | Pandas / NumPy / SciPy | Feature engineering, tracing |

## 5. Detection Pipeline

```mermaid
flowchart TD
    A[Raw transactions] --> B[Feature engineering<br/>behavioural + structural]
    B --> C{Leakage audit<br/>post-investigation fields excluded}
    C --> D[SMOTE on train fold only]
    D --> E[XGBoost]
    D --> F[LightGBM]
    D --> G[Random Forest]
    D --> H[Isolation Forest]
    E & F --> I[Stacked logistic blend]
    G --> I
    I --> J[Calibrated mule probability]
    H --> K[Anomaly signal]
    J --> L[SHAP per-account reasons]
    J --> M[Priority lead score]
    K --> M
    N[Complaint taint<br/>scored separately] --> M
    M --> O[5-level graduated response]
```

**Complaints are never a model input.** They are scored separately and merged only at prioritisation, so no signal is counted twice.

## 6. Machine Learning Engine

| Component | Role |
|---|---|
| **XGBoost + LightGBM** | Gradient-boosted core, combined by a per-fold logistic stacking blend |
| **Random Forest** | `class_weight='balanced'` diversity member |
| **Isolation Forest** | Unsupervised anomaly context (standalone signal, not the classifier) |
| **SMOTE** | Class-imbalance handling, **applied to the training fold only** |
| **Sigmoid calibration** | Probabilities usable for thresholding and tiering |
| **SHAP** | Per-account feature attribution rendered as plain-English reasons |

**Leakage discipline.** Real-data validation surfaced post-investigation fields (e.g. a `FRAUD_SUSPECTED` flag, correlation ≈ 0.97) that inflated AUROC to 0.9999. They were excluded, and the pipeline now runs a **residual-leak univariate-AUROC check**. Scalers and SMOTE are fit on the train fold only. The audit trail lives in [`_archive_dev_scripts/`](_archive_dev_scripts/).

## 7. Graph Intelligence

Roles are assigned from **transaction-graph shape alone** — account names are never read, and a test enforces that renaming accounts cannot change roles or scores.

| Role / Analysis | Signal |
|---|---|
| 🔴 **Criminal / Kingpin** | Terminal convergence of traced victim funds |
| 🟠 **Dealer** | High fan-in from mules, near-zero retention, rapid onward flow |
| 🟡 **Hawala broker** | Bidirectional netting-style flows across clusters |
| 🟡 **Shell company** | Pass-through with no organic activity |
| 🟡 **Recruiter** | Fan-out to newly active accounts |
| 🔴 **Crypto gateway** | Concentrated exit to off-ramp accounts |
| **Community detection** | Dense subnetworks of coordinated accounts |
| **Coordination detection** | Synchronised activity across accounts |
| **Convergence analysis** | Where separate victim chains merge |
| **Identity fusion** | Shared device/IP/phone linking apparent strangers |
| **Reverse-chain analysis** | Walk backwards from an exit point to the coordinator |

## 8. Money-Trail Tracing

Time-ordered, **amount-proportional** forward tracing of victim money:

- Money **cannot flow backwards in time**
- Taint is **proportional** to the amount moved onward
- The victim's origin account is never listed as "exposed"
- Output: the **heaviest chain** from any victim-hit mule to any downstream account, with timestamps and traceable amounts

> Tracing estimates how much victim money *could* have reached an account. It is an investigative lead, not proof.

## 9. Graduated Response & Evidence Packages

| Level | Score | Example mapping |
|---|---|---|
| 🔴 **CRITICAL** | 88–92+ | Criminal, crypto gateway — immediate escalation |
| 🟠 **HIGH** | ~75 | Dealer — freeze-tier review |
| 🟡 **MEDIUM** | mid | Hawala, shell, recruiter — enhanced monitoring |
| 🟢 **LOW** | low | Routine watch |
| ⚪ **CLEAR** | — | No action |

Every escalated account gets a **court-ready evidence package** (`/evidence/{account_id}`) with classification, flags, SHAP explanation and regulatory alerts, and every incident gets a **one-page printable report** (`/report/incident/{id}`): victims, loss, accounts, chain, timeline, recommended action, and a plain-language note that findings are leads, not proof.

## 10. Evaluation & Evidence

### 10.1 Held-out synthetic benchmark

Reproduce: `python3 backend/benchmark.py` (`--quick` for a smoke test).

**Protocol.** Train on networks with seeds `{1, 2}`; test on *different* networks with seeds `{11, 12, 13}` — different accounts, different rings. The baseline is the three classic threshold rules with thresholds **tuned on the training networks**. The world includes hard negatives (small traders, crowdfunds, payment aggregators, shared-NAT devices, affluent customers), stealth mules, structuring under the reporting cap, and 4 % undiscovered mules (label noise).

| Setting | Detector | AUROC | Mules found in top-k | Reviewed for 80 % recall |
|---|---|---|---|---|
| Evasive criminals | Threshold rules (tuned) | 0.61 | 11 % | ~930 |
| Evasive criminals | **TraceNetX** | **0.998** | **95 %** | **~88** |
| Stress (all mules stealthy) | Threshold rules (tuned) | 0.59 | 9 % | ~890 |
| Stress (all mules stealthy) | **TraceNetX** | **0.999** | **96 %** | **~91** |

**Ablation** (evasive setting): ML behavioural → ML + graph → full TraceNetX (+ complaint taint) all reach AUROC ≈ 0.998. Behavioural features do the detection work; graph and complaint layers add **prioritisation, collector discovery and evidence** rather than raw AUROC.

→ An investigator reviews **~90 accounts instead of ~900** to find 80 % of mules.

### 10.2 Nested cross-validation (real-label dataset)

Stratified nested CV — 5 repeats × 5 outer × 3 inner folds, sigmoid-calibrated XGBoost, F1-optimal threshold chosen **only on inner out-of-fold predictions** (`backend/nested_cv_results.json`):

| Metric | Mean | Std |
|---|---|---|
| Precision | 0.880 | 0.075 |
| Recall | 0.731 | 0.095 |
| F1 | 0.793 | 0.057 |
| AUROC | 0.991 | 0.013 |

### 10.3 Real-data validation

Validated against the Bank of India CyberShield Hackathon 2026 dataset (9,082 accounts, 81 confirmed mules) via `GET /ml/real-data-validation`. After removing label leakage, the stacked XGBoost + LightGBM ensemble reaches **AUROC 0.996 · AUPRC 0.930 · precision 0.971 · recall 0.814** under stratified 5-fold CV. The dataset is not redistributed in this repository.

## 11. Quick Start

### Prerequisites
Python 3.11+ · Node 18+ · Docker (for Neo4j) · Git

### Setup

```bash
# 1 ── Graph database (optional — app degrades gracefully without it)
docker run -d --name neo4j --restart unless-stopped \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 \
  -v neo4j_data:/data neo4j:5

# 2 ── Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt        # includes relate-db
uvicorn main:app --port 8001
# health → http://localhost:8001/health

# 3 ── Frontend (new terminal)
cd frontend/tracenetx-ui
npm install
REACT_APP_API_URL=http://localhost:8001 npm start
# UI → http://localhost:3002
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3002 |
| API + Swagger | http://localhost:8001/docs |
| Health | http://localhost:8001/health |
| Neo4j Browser | http://localhost:7474 |

> **Without Neo4j:** ML scoring, complaint correlation, timelines, priority leads and incident reports all work. Only graph-database views return a clear `503 — start Neo4j` message, and `/health` reports `"status": "degraded"`.

## 12. API Reference

Interactive docs at `/docs` (Swagger) once the backend is running.

<details>
<summary><b>🔍 Investigation & evidence</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| GET | `/investigation/priority` | Ranked leads with every sub-score |
| GET | `/timeline/{account}` | Per-account event timeline + money trail |
| GET | `/complaints/trail/{account}` | Complaint-linked victim-money trace |
| GET | `/case/{account}` | Relate-backed Case File page (trail to dealer, victims, notes) |
| GET | `/report/incident/{id}` | Printable incident report |
| GET | `/evidence/{account_id}` | Court-ready evidence package |
| GET | `/response/{risk_score}` | Graduated response for a score |
| GET | `/alerts` | Active high-risk alerts |
| GET | `/export` | Flagged-account export |

</details>

<details>
<summary><b>🤖 Machine learning & validation</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| GET | `/ml/model-info` | Model composition and training provenance |
| GET | `/ml/analyze` | Score all accounts |
| GET | `/ml/account/{account_id}` | Single-account score + SHAP reasons |
| GET | `/ml/real-data-validation` | Leak-free real-dataset CV metrics |
| GET | `/ml/nested-cv-validation` | Nested-CV results |
| GET | `/model-validation` | Model validation summary |
| GET | `/benchmark` | Synthetic benchmark (with disclosure) |

</details>

<details>
<summary><b>🕸️ Graph & intelligence</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| GET | `/graph` | Spider Map nodes/edges |
| GET | `/account/{account_id}` | Account panel (totals, complaints) |
| GET | `/filter` | Filtered graph view |
| GET | `/path` | Path between two accounts |
| GET | `/dashboard` | Dashboard aggregates |
| GET | `/intelligence/full` | All intelligence modules |
| GET | `/intelligence/reverse-chain/{account_id}` | Backward trace to coordinator |
| GET | `/intelligence/community` | Community detection |
| GET | `/intelligence/coordination` | Coordination detection |
| GET | `/intelligence/recruitment` | Recruiter detection |
| GET | `/intelligence/convergence` | Convergence analysis |
| GET | `/intelligence/identity-fusion` | Shared-identifier linking |
| GET | `/temporal/analyze` | Temporal patterns, all accounts |
| GET | `/temporal/account/{account_id}` | Temporal patterns, one account |
| GET | `/city/flows` | City-level money flows |

</details>

<details>
<summary><b>📦 Datasets & statements</b></summary>

| Method | Endpoint | Description |
|---|---|---|
| POST | `/dataset/upload` | Upload a transaction CSV |
| GET | `/dataset/list` | List datasets |
| POST | `/dataset/activate/{dataset_id}` | Switch active dataset |
| GET | `/soa/overview` | Statement-of-account overview |
| GET | `/soa/ranked` | Ranked statement holders |
| GET | `/soa/holder/{holder_id}` | Holder detail |
| GET / POST | `/soa/verdicts`, `/soa/verdict/{holder_id}` | Investigator verdicts |
| GET | `/soa/report/{holder_id}` | HTML report |

</details>

## 13. Bring Your Own Dataset

Required columns: `sender_id`, `receiver_id`, `amount`, `timestamp`. Optional columns (e.g. `sender_ip`) are defaulted if absent.

```bash
curl -F "file=@my_transactions.csv" http://localhost:8001/dataset/upload
curl http://localhost:8001/dataset/list
curl -X POST http://localhost:8001/dataset/activate/<dataset_id>
```

Once activated, the Spider Map, ML scores, temporal analysis, dashboard and city view all re-compute from the new data. **The model is trained on labelled simulated rings and *scores* your data — it never learns from the data it judges.**

**Statement-of-account (SOA) ingestion**

```bash
python3 backend/soa_loader.py <folder-with-*_SOA.xls*> soa_out
python3 backend/soa_score.py soa_out 50
```

SOA scoring is **unsupervised** (weighted percentile ranks with human-checkable reasons). Holder names are hashed to IDs; **never commit input statements or generated CSVs**.

## 14. Frontend

| Tab | Purpose |
|---|---|
| **Dashboard** | Network KPIs, risk distribution, model validation |
| **Spider Map** | Force-directed graph; roles and risk-coloured nodes |
| **Investigation** | Prioritised leads with ML / complaint / baseline sub-score bars |
| **Timeline** | Account timeline, complaint markers (◆), heaviest money chain |
| **Path Finder** | Shortest/heaviest path between accounts |
| **Filter Panel** | Slice by risk, amount, role |
| **City Map / Hotspots** | Geospatial fraud concentration and inter-city flows |
| **ScamShield** | Digital-arrest scam stage detection from transcripts |
| **Alerts** | Live high-risk alert feed |
| **SOA Ranking** | Statement-holder risk ranking |
| **Dataset** | Upload and activate datasets |

**Design language:** Bloomberg-terminal — deep navy, amber-gold `#F59E0B`, IBM Plex Mono.

## 15. Project Structure

```text
Tracenetx/
├── backend/
│   ├── main.py                 # FastAPI app, routes, Neo4j health
│   ├── ml_pipeline.py          # Ensemble training / scoring / SHAP
│   ├── features.py  baseline.py
│   ├── trail.py                # Time-ordered, amount-proportional tracing
│   ├── complaints.py           # Complaint ↔ account ↔ incident correlation
│   ├── graph.py  graph_intelligence.py  graph_evidence.py  roles.py
│   ├── investigation.py        # Priority-lead fusion
│   ├── timeline.py  lstm_temporal.py
│   ├── geospatial.py  scam_detection.py
│   ├── case_file.py            # Relate single-file Case File (store: data/tracenetx.rl)
│   ├── response_engine.py  report.py
│   ├── soa_loader.py  soa_score.py  soa_api.py
│   ├── dataset_manager.py
│   ├── simulator.py            # Ground-truth labelled network simulator
│   ├── benchmark.py  real_validation.py
│   ├── tests/test_core.py  test_case_file.py
│   ├── Dockerfile  Procfile  requirements.txt
├── frontend/tracenetx-ui/      # React 19 app
├── data/tracenetx.rl           # Relate single-file case graph (committed)
├── docs/                       # Research paper, architecture PDF, sample export
├── _archive_dev_scripts/       # Leakage-audit & CV experiment history
├── DEMO.md                     # 3-minute judge demo script
└── start-tracenetx-v2.sh       # Legacy launcher (use the manual setup above)
```

## 16. Configuration

| Variable | Default | Purpose |
|---|---|---|
| `NEO4J_URI` | `bolt://localhost:7687` | Neo4j Bolt endpoint |
| `NEO4J_USER` | `neo4j` | Neo4j user |
| `NEO4J_PASSWORD` | `password123` | Neo4j password — **change outside local dev** |
| `PORT` | `8080` (container) | Backend port in Docker / Procfile |
| `REACT_APP_API_URL` | — | Backend URL used by the frontend |

## 17. Deployment

**Backend (Docker)**

```bash
cd backend
docker build -t tracenetx-api .
docker run -p 8080:8080 \
  -e NEO4J_URI=bolt://<host>:7687 -e NEO4J_PASSWORD=<secret> \
  tracenetx-api
```

**Frontend** — `npm run build`; ships with Firebase Hosting config and is deployed on Vercel at [tracenetx-ten.vercel.app](https://tracenetx-ten.vercel.app).

**Production hardening checklist:** restrict CORS origins (currently `*`), rotate Neo4j credentials, put the API behind TLS and authentication, and keep SOA inputs out of version control.

## 18. Testing

```bash
cd backend && pip install pytest && python3 -m pytest -q
```

The suite encodes the platform's invariants:

- Money cannot flow backwards in time
- Taint follows the forward chain and is amount-proportional
- Origin accounts are never listed as exposed
- Simulator is deterministic and labelled
- Complaints only name first-hop accounts
- Priority leads rank the collector first
- Coordinators are never labelled victims
- **Renaming accounts does not change roles or scores**
- Incident reports render and HTML-escape correctly
- The model is trained on simulated data, not on uploads
- SOA endpoints degrade cleanly without data

## 19. Design Principles

1. **Explain everything.** Every score decomposes into visible sub-scores and SHAP reasons.
2. **Leads, not verdicts.** Output supports human investigators; it never claims proof.
3. **Structure over names.** Roles come from graph shape; tests prove it.
4. **No double-counting.** Complaints are scored beside the model, never inside it.
5. **No leakage.** Train-fold-only preprocessing, leak audits, nested CV.
6. **Degrade gracefully.** One failed dependency must not take down the investigation.
7. **Disclose limits.** Synthetic results are labelled synthetic.

## 20. Limitations & Honest Disclosure

- The benchmark world is **synthetic and authored by us** (`simulator.py`). Results show coverage of the typologies we encoded, **not** guaranteed accuracy on arbitrary real bank data.
- Behavioural features drive detection; complaint signals add little to AUROC and mainly help **prioritisation, collector reach and evidence**.
- Tracing quantifies funds that *could* have reached an account — a lead, not proof.
- Temporal analysis is **deterministic rule/window logic**, not a trained neural network.
- The Case File uses the bundled demo data (`backend/transactions.csv`, `complaints.csv`) and does not follow datasets uploaded in the app. The Spider Map and other graph views still use Neo4j.
- Isolation Forest is used as contextual anomaly signal; its standalone performance is modest.
- Real-data figures come from a hackathon dataset with 81 positives; confidence intervals are wide (see nested-CV std).

## 21. Roadmap

- [ ] Real-data pilot with a partner bank
- [ ] Authentication, RBAC and audit logging
- [ ] Streaming ingestion (Kafka) for near-real-time scoring
- [ ] Cross-bank federated graph signals (privacy-preserving)
- [ ] Case-management integration (verdict feedback → active learning)
- [ ] CI pipeline (tests + lint) and container compose file

## 22. Author

**Shravan Khanal** — solo build: ML, backend, graph intelligence, Relate Case File and frontend.
B.E. CSE (Cybersecurity), Sri Sairam Engineering College, Chennai · OWASP Sri Sairam · GitHub [`learnfast12`](https://github.com/learnfast12)

<div align="center">

*Built to find the collector no victim ever paid.* 🕸️

</div>
