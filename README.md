# CyberNetX

### Detect. Trace. Act.

An end-to-end scam defense platform that stops fraud **before the victim clicks**, then follows the money **back to the dealer** who runs the network.

**Live demo:** https://tracenetx-ten.vercel.app
*(hosted on free tiers, so the first load can take ~30-60 seconds to wake up)*

> Consolidated snapshot of prior work by **Team OMEGA 404**, Sri Sairam Engineering College, Chennai.
> 🏆 1st place (Overall Winner), Zero Origin 2026 · 🏆 Red Shield Hackathon 2026 winner (TraceNetX v1) · Finalist, BOI CyberShield Hackathon 2026

---

## Why this exists

It started with a family member who lost about ₹70-80k to a fake "2 hours left to pay your credit card bill" link. Two gaps showed up:

1. **Link checkers are reactive.** VirusTotal-style tools make you paste a link manually, and they only block links already known to be bad. Brand-new scam links slip through.
2. **Investigators catch only the end mule.** Mule accounts are disposable. Tracing takes months, and tools usually just freeze an account without explaining why. The dealer who coordinates everything stays hidden.

CyberNetX closes both gaps with two connected systems.

---

## Architecture

```
 Victim side                                   Investigator / bank side
┌────────────────────────┐   payee intel      ┌─────────────────────────────┐
│       ShieldNetX       │ ─────────────────▶ │          TraceNetX          │
│  link + APK protection │ POST /api/         │  graph + ML investigation   │
│  (Android, Chrome)     │   investigate      │  (Neo4j, FastAPI, React)    │
└────────────────────────┘                    └─────────────────────────────┘
   block / warn / ban / report                  trace to dealer · evidence package
```

### ShieldNetX: protects the victim
- **Link interception before the browser opens.** Set as the default link handler on Android, so it sits between WhatsApp/SMS/Instagram and the destination. A Chrome extension covers desktop.
- **Multi-signal risk engine.** No single signal blocks a link. A weighted score combines:
  - Crowd signals: click velocity, dwell time, geo velocity, sender trust
  - Content and external signals: WHOIS/RDAP domain age, certificate transparency, typosquatting and punycode, DNS/ASN/TLD reputation, SSL age
- **Ghost Sandbox.** Server-side analysis of a page's HTML/JS behavior in seconds.
- **APK analysis.** Static analysis and sandboxing plus LLM code interpretation for fraudulent apps.
- **Explainable.** The user sees why a link was blocked, and a guardian is alerted.
- **Automatic response.** Block, warn, ban to a shared blocklist, or report.
- **Privacy by design.** Only a hashed URL, an anonymous ID, timing and coarse location are collected. No chat content and no browsing history.

### TraceNetX: hunts the network
- **Auto-seeded investigations.** Payee details from blocked scams (UPI ID, account, phone, domain, IP) become leads.
- **Backward tracing to the dealer.** Traces from the exit point back to where the money converges, because mules are replaceable and the dealer is not.
- **Graph intelligence (Neo4j).** Reverse chain analysis, hawala broker signatures, shell company detection, batch recruitment detection, coordination and convergence analysis, crypto gateway monitoring.
- **ML ensemble.** XGBoost, LightGBM, Random Forest and Isolation Forest, with SMOTE and SHAP explanations per account.
- **5-level graduated response.** CRITICAL, HIGH, MEDIUM, LOW, CLEAR, each with a recommended action. A human investigator makes the final call.
- **One-click Evidence Package.** STR flag, I4C cross-reference, FIR summary and fund-flow chains.
- **Visual intelligence.** Spider Map with role-based node colors, City Map hotspots, Temporal view, Dashboard and ML Analysis.
- **Plug-and-play datasets.** Upload a dataset and every tab rebuilds from it.
- **Extra modules.** Digital Arrest scam detection (NLP with escalation tracking) and geospatial crime hotspot intelligence.
- **Behavior-based detection.** Roles come from graph structure, never from account names.

### Herd immunity
TraceNetX takes three intake paths: bank-side behavioral detection, victim and complaint reports, and ShieldNetX payee intel as a sensor network. Flagged payee accounts can be pushed to banks for pre-transfer warnings, so people who never installed ShieldNetX are protected too.

---

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React.js, Cytoscape.js, Chrome Extension (JavaScript) |
| Mobile | Flutter, Kotlin Accessibility Service |
| Backend | Python, FastAPI, Uvicorn |
| ML / AI | XGBoost, LightGBM, scikit-learn, Isolation Forest, SHAP, imbalanced-learn, LLM-assisted APK analysis (Groq) |
| Graph | Neo4j, NetworkX |
| Threat intel | WHOIS/RDAP, Certificate Transparency, DNS/ASN reputation, sandbox HTML/JS analysis |
| Deployment | Vercel, Render, Neo4j Aura |

---

## Quickstart

> Folder names below may differ in your checkout. Adjust the paths to match.

**1. Neo4j**
```bash
docker run -d --name neo4j -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/<your-password> neo4j:latest
```

**2. Backend**
```bash
cd tracenetx/backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # set NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
uvicorn main:app --port 8001
```

**3. Frontend**
```bash
cd tracenetx/frontend/tracenetx-ui
npm install
npm start
```

Open the app, then use the **Dataset** tab to upload data or explore the built-in demo network.

---

## Honest status

- Working prototype, with the full stack deployed live.
- The TraceNetX demo runs on **synthetic data** (21 accounts, 42 transactions traced end to end, top risk score 92/100, flagged CRITICAL).
- No customers yet. Blockers: real data access (banks, I4C), DPDP Act privacy review, and a controlled pilot to calibrate false positives.
- Looking for one pilot partner (bank, fintech or cyber cell).

## Business model

Institutions pay, users stay free. ShieldNetX is free for everyday users (reach plus crowd signals). Banks, fintechs and payment apps pay for TraceNetX licenses, a per-check pre-transfer risk API, and a threat-intel feed (shared blocklist and payee intel).

## Roadmap

LSTM lifecycle modeling · visual-impersonation checks (logo and DOM fingerprinting) · Kafka real-time streaming · I4C/NCRP/FIU-IND feed integration · ESP32 router-plug appliance for network-wide protection

---

## Team

**Team OMEGA 404**, Sri Sairam Engineering College, Chennai
Shravan Khanal C ([@learnfast12](https://github.com/learnfast12))

## Disclaimer

Research and demonstration project. Demo data is synthetic. It is not a substitute for official fraud reporting channels. Report cyber fraud at **cybercrime.gov.in** or call **1930**.
