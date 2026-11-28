# Akhessai — AI-Assisted Special Education Assessment Platform

**Akhessai** is a multi-role clinical assessment platform for special-education case management. It combines a deterministic rule-based scoring engine, a Retrieval-Augmented Generation (RAG) pipeline over Arabic clinical guidelines, and an LLM report generator to help licensed specialists produce evidence-grounded assessment reports for children with developmental, behavioral, and learning needs.

The application UI and clinical content are in Modern Standard Arabic (RTL) — the platform is built for Arabic-speaking parents, teachers, and clinicians. This document covers the technical architecture in English.

> **Status:** Proof of Concept. Not certified for HIPAA/GDPR or clinical deployment. See [Disclaimers](#disclaimers).

## Live deployment

| | |
|---|---|
| **Platform (frontend)** | [frontend-rust-rho-unmixly180.vercel.app](https://frontend-rust-rho-unmixly180.vercel.app) |
| **API (backend)** | [backend-nine-bice-71.vercel.app](https://backend-nine-bice-71.vercel.app) — interactive docs disabled in production (`docs_url=None` unless `APP_ENV=development`, see [`main.py`](backend/main.py)) |
| **Database** | Neon (managed Postgres), connected via pooled `DATABASE_URL` |
| **Hosting** | Vercel — frontend and backend are two independent projects, wired together by a same-origin `/api/*` rewrite (see [`frontend/vercel.json`](frontend/vercel.json) and [DEPLOYMENT.md](DEPLOYMENT.md)) |

**Getting access** — there are no public demo passwords in this repo on purpose (a README is public; a login system that ships its own passwords isn't one). Two ways in:
- **Parent / Teacher** — self-register from the login screen (`POST /auth/register`, see [API surface](#api-surface)). These two roles are open by design: a parent needs no prior invitation to register their own child.
- **Specialist / Admin** — not self-serve, on purpose (these roles see every case and can approve clinical reports). An existing admin creates the account directly against the database with [`backend/scripts/create_user.py`](backend/scripts/create_user.py) — an interactive script that prompts for the connection string and a password with `getpass` (nothing is echoed, logged, or written to disk).

---

## Table of Contents

1. [What it does](#what-it-does)
2. [Architecture](#architecture)
3. [How a report gets built — end to end](#how-a-report-gets-built--end-to-end)
4. [The rule-based evaluator](#the-rule-based-evaluator)
5. [The RAG pipeline](#the-rag-pipeline)
6. [LLM report generation](#llm-report-generation)
7. [Roles & access control](#roles--access-control)
8. [Security & privacy](#security--privacy)
9. [Tech stack](#tech-stack)
10. [Project structure](#project-structure)
11. [Frontend architecture — how the React app is built](#frontend-architecture--how-the-react-app-is-built)
12. [Backend integration guide](#backend-integration-guide)
13. [Setup & running locally](#setup--running-locally)
14. [API surface](#api-surface)
15. [Disclaimers](#disclaimers)
16. [Porting the assessment engine to another stack (.NET)](#porting-the-assessment-engine-to-another-stack-net)

---

## What it does

A child goes through a multi-informant screening (parent, teacher, and licensed specialist each answer questions across 17 developmental domains). The platform:

1. Scores every domain with a transparent, auditable rule engine — no black-box scoring.
2. Flags which of 6 clinical specialties are relevant, and how urgently (priority tiering).
3. Retrieves the 6 most relevant clinical guideline documents from a 500-document Arabic knowledge base (380 of them written from 206 named public sources) via semantic vector search.
4. Feeds the scores, flags, and retrieved guidelines to an LLM, which drafts a structured clinical report (summary, differential considerations, SMART goals, intervention plan, school accommodations, home program, referrals, follow-up goals, caveats).
5. Routes the draft to a licensed specialist for review, editing, and approval before it becomes an official record.

The AI never outputs a standalone diagnosis — every generated report is explicitly framed as "indicators requiring specialist review," and every report requires human sign-off before approval.

<table>
<tr>
<td width="25%"><img src="docs/walkthrough/parent-flow/01-register-child-form.jpg" width="100%"><br><sub>Parent: register a child</sub></td>
<td width="25%"><img src="docs/walkthrough/teacher-flow/09-teacher-question.jpg" width="100%"><br><sub>Teacher: school-environment questions</sub></td>
<td width="25%"><img src="docs/walkthrough/results/18-domain-severity-scores.jpg" width="100%"><br><sub>Deterministic severity scores</sub></td>
<td width="25%"><img src="docs/walkthrough/results/19-ai-report-summary.jpg" width="100%"><br><sub>AI-drafted report summary</sub></td>
</tr>
</table>

More screenshots, all roles, end to end: [`docs/walkthrough`](docs/walkthrough/README.md).

---

## Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐     ┌──────────────┐
│  Frontend    │────▶│  FastAPI Backend  │────▶│  Rule Evaluator  │────▶│  RAG Search   │
│  React + TS  │     │  JWT + RBAC       │     │  (deterministic) │     │  (pgvector /  │
│  Tailwind    │◀────│                   │◀────│                  │◀────│   in-memory)  │
└─────────────┘     └──────────────────┘     └─────────────────┘     └──────┬───────┘
                                                                              │
                                                                              ▼
                                                                    ┌──────────────────┐
                                                                    │  LLM (gpt-oss-120b │
                                                                    │  on Cloudflare     │
                                                                    │  Workers AI)       │
                                                                    └──────────────────┘
```

- **Frontend** — React 18 + TypeScript + Vite + Tailwind CSS, RTL-first layout, 4 role-scoped dashboards (parent, teacher, specialist, admin).
- **Backend** — FastAPI (Python), stateless JWT auth, SQLAlchemy ORM (SQLite for local dev, PostgreSQL in Docker Compose).
- **Rule Evaluator** — pure Python + a YAML rules config. No ML involved; every threshold and weight is inspectable and testable.
- **RAG Pipeline** — `baai/bge-m3` embeddings (1024-dim, called through the OpenRouter embeddings API) over a curated 500-document Arabic clinical corpus, stored in Postgres + pgvector (`rag_documents`, next to the relational data on Neon) with an in-memory cosine-similarity fallback when no Postgres RAG database is configured.
- **LLM Layer** — `@cf/openai/gpt-oss-120b` on Cloudflare Workers AI (fallback `@cf/mistralai/mistral-small-3.1-24b-instruct`, then OpenRouter as a last resort), constrained to a strict JSON schema validated with Pydantic before it ever reaches the client. Embeddings stay on OpenRouter (`baai/bge-m3`).

---

## How a report gets built — end to end

1. **Data collection.** Parent, teacher, and specialist each answer questions from a bank tagged by domain (`domain_tags`) and weighted by clinical relevance (`weight`). Answers are 0–4 Likert-style responses converted to a 0–100 points scale.
2. **Domain scoring.** The evaluator computes a weighted average per domain, per informant, and combined across informants.
3. **Specialty triggering.** Each of the 6 specialties has a domain group and two thresholds (an average threshold across its domains, and a higher single-domain threshold). A specialty activates if either condition is met — plus any age-band gating (e.g. `learning_disabilities` requires school age).
4. **Severity & priority.** Every domain gets a 1–5 severity level from its score. The highest severities across domains roll up into a `Priority 1 / 2 / 3` triage tier, with an explicit Arabic rationale string.
5. **Cross-informant discrepancy detection.** If parent and teacher scores for the same domain diverge by more than a configured delta, it's flagged — this is a real clinical signal (context-dependent symptom presentation).
6. **RAG query construction.** The top-scoring domains and active specialties are turned into a natural-language query, filtered by specialty tag and age band, and embedded.
7. **Vector search.** The query embedding is compared via cosine similarity against the pre-computed embeddings of the filtered document subset; the top 6 documents are selected.
8. **Prompt assembly.** A system prompt (fixed rules: no independent diagnosis, no fabricated numbers, must flag insufficient data) plus a structured user prompt (case data, domain scores, strengths, differential-diagnosis hints, redacted specialist notes, the 6 retrieved documents) is sent to the LLM.
9. **Structured generation.** The LLM returns strict JSON (`response_format: json_object`, `temperature: 0.15`), validated against a 10-field Pydantic schema. A safe fallback response is returned if the call fails or validation fails.
10. **Human review.** The specialist edits the draft in the UI and explicitly approves it — only then is it persisted as an official report and logged to the audit trail.

---

## The rule-based evaluator

`backend/rules/evaluator.py` + `backend/rules/rules_config.yaml`

This is intentionally **not** ML — every decision is a readable threshold in YAML, so a clinician can audit exactly why a specialty triggered or a case was marked urgent.

**17 domains**, grouped into **6 specialties**:

| Specialty | Domains | Avg. threshold | Single-domain threshold | Age gate |
|---|---|---|---|---|
| `autism` | social_communication, restricted_repetitive, pragmatic_language | ≥ 55 | ≥ 70 | — |
| `adhd` | attention, hyperactivity, impulsivity, executive_function | ≥ 60 | ≥ 75 | ≥ 48 months |
| `speech_language` | expressive_language, receptive_language, articulation, pragmatic_language | ≥ 50 | ≥ 65 | — |
| `learning_disabilities` | academic_skills, executive_function | ≥ 60 | ≥ 75 | 6–18 only |
| `sensory_processing` | sensory_reactivity, vestibular, proprioceptive | ≥ 55 | ≥ 70 | — |
| `behavior_emotional` | emotional_regulation, externalizing, internalizing | ≥ 55 | ≥ 70 | — |

- `pragmatic_language` is shared between `autism` and `speech_language`; `executive_function` is shared between `adhd` and `learning_disabilities` — a high score there can co-trigger both, which is exactly what feeds the differential-diagnosis hinting in the LLM prompt.
- **Severity bands:** Level 1 (0–19.99, minimal) through Level 5 (80–100, severe).
- **Priority matrix:** Priority 1 (any Level-5 domain, ≥2 Level-4 domains, or a specialist safety flag), Priority 2 (one Level-4, ≥2 Level-3, or a cross-informant discrepancy), else Priority 3.
- **Strengths profile:** any domain scoring ≤ 25 is surfaced as a clinical strength, not just a challenge — the report prompt explicitly requires the LLM to acknowledge it.

---

## The RAG pipeline

| Piece | Where |
|---|---|
| Retrieval (`search_guidelines`) | [`backend/rag/pipeline.py`](backend/rag/pipeline.py) |
| Corpus (text) | [`backend/rag_data/documents/corpus.jsonl`](backend/rag_data/documents/corpus.jsonl) |
| Vectors (versioned copy) | [`backend/rag_data/embeddings/`](backend/rag_data/embeddings/) — see [`backend/rag_data/README.md`](backend/rag_data/README.md) |
| Full integration guide for another backend (C#/.NET) and app (Flutter): questions, scoring, retrieval, prompt, keys | [`backend/rag_data/INTEGRATION.md`](backend/rag_data/INTEGRATION.md) |
| Vector store | Neon Postgres + pgvector, table `rag_documents` ([`backend/rag/schema.sql`](backend/rag/schema.sql)) |
| Loader | [`backend/rag/ingest.py`](backend/rag/ingest.py) |
| Quality tooling | `validate_corpus.py`, `dedup_check.py`, `coverage_report.py`, `demand_report.py`, `evaluate.py` in [`backend/rag/`](backend/rag/) |

**Corpus:** 500 Arabic clinical guideline documents, closed at 500. Each one is tagged by specialty,
domain (the 17 question-bank domains), age band, category (glossary / strategy / goals / referral)
and audience (parent / teacher / specialist / all). The original 120 documents are kept as legacy
records; the other **380** are written as original Arabic text (no copied source text) from **206
public pages on 28 websites**, each read live, with `source_name`, `source_url`, `license` and
`accessed_at` on the record. Every source page is listed in
[`backend/rag_data/SOURCES.md`](backend/rag_data/SOURCES.md).

| | |
|---|---|
| By specialty | behaviour & emotional 123 · speech & language 96 · ADHD 95 · autism 70 · learning disabilities 61 · sensory processing 55 |
| By audience | parent 208 · teacher 107 · specialist 60 · all audiences 125 |
| By age band | 0–6: 156 · 6–18: 245 · any age: 99 |
| By category | strategy 229 · glossary 152 · referral 97 · goals 22 |
| Largest sources | ASHA 41 · AACAP Facts for Families 36 · CDC 35 · Child Mind Institute 34 · NHS 33 · Nemours KidsHealth 31 · Understood.org 30 · NIMH 28 · UK Department for Education (early years) 20 · NICHD 18 · Berkshire Healthcare NHS FT 15 · AAP HealthyChildren 14 · NIDCD 10 · WHO, National Autistic Society, NICE, Harvard Center on the Developing Child, Saudi MOH and several NHS trusts |

No website supplies more than 15% of the corpus (largest: 8.2%).

**How quality was kept while the corpus grew** (batch by batch, 43 batches, each one a merged PR):
every new document had to pass `validate_corpus.py` (schema, source fields, 15% per-source cap) and
`dedup_check.py` (no near-duplicates, cosine ≥ 0.97 rejected). Then the 48-query evaluation set was
re-run and the top 6 results of every query were compared before and after the batch. A document
that pushed a correct result out of the top 6 without being a correct answer itself was removed
(more than a dozen documents were dropped this way, mostly general "hub" pages that crowd out specific ones).
Final retrieval quality on the 48 Arabic queries (parent, teacher, specialist, clinical-observation
and Egyptian/Gulf dialect questions): **Precision@6 0.809** (about 5 of the 6 documents handed to the
report are about the child's exact problem), **MRR 0.932** (the first result is correct in about 93%
of queries), Recall@6 0.847. Full history: [`backend/rag/EVAL_RESULTS.md`](backend/rag/EVAL_RESULTS.md).
Coverage per domain × age band × audience: `python -m rag.coverage_report`.

**Embeddings:** `baai/bge-m3` (1024 dims, multilingual, strong on Arabic) through the **OpenRouter
embeddings API**, using the same `OPENROUTER_API_KEY` as the report LLM — no model weights, no
torch, in the deployed function. Chosen by a measured bake-off on 48 Arabic queries
([`backend/rag/EVAL_RESULTS.md`](backend/rag/EVAL_RESULTS.md)). `EMBEDDING_PROVIDER=local`
switches to in-process sentence-transformers for offline experiments
(`pip install -r requirements-local.txt`).

**Retrieval flow:**

1. **Filter** by the child's active specialties, age band (`any` always passes) and elevated domains (level ≥ 3).
2. **Embed** the query (`baai/bge-m3` via OpenRouter).
3. **Score** by cosine similarity, +0.05 for `goals` / `strategy` documents.
4. **Cover every elevated domain:** with two or more elevated domains, each one (most severe first) gets its best document before the remaining slots are filled by score (`cover_domains`). Over 101 simulated report profiles this raised "every elevated domain has a document" from 89% to 96%, with no change on the 48-query evaluation set.
5. **Return** the top 6 to the report generator.

All of it is one SQL query against `rag_documents`. Fallbacks: if the embeddings API fails, Postgres
Arabic full-text search; if the database is unreachable or `RAG_DATABASE_URL` is not Postgres,
in-memory cosine search using the committed vectors in `rag_data/embeddings/`.
`RAG_STORE=memory` forces the in-memory path (tests).

**Loading / updating** (offline, idempotent — no DELETE/DROP, unchanged documents are skipped):

```bash
cd backend
python -m rag.ingest --init-schema   # validate, dedup, embed changed docs, upsert to Neon, export vectors
python -m rag.evaluate --check       # Recall@6 / MRR must not regress vs rag/eval_baseline.json
python -m rag.parity_check           # pgvector results == in-memory results
```

---

## LLM report generation

`backend/llm/client.py`

- **Model:** `@cf/openai/gpt-oss-120b` on **Cloudflare Workers AI**, through its OpenAI-compatible endpoint `POST https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/v1/chat/completions` (`Authorization: Bearer {CLOUDFLARE_API_TOKEN}`). Chosen by a comparison on a real report prompt: valid JSON in every run, about 20–30 s per report, detailed Arabic with measurable goals. If it errors or its output fails the schema, `@cf/mistralai/mistral-small-3.1-24b-instruct` (about 15 s) is tried, then — only if `OPENROUTER_API_KEY` is set — `google/gemini-2.5-flash` on OpenRouter. `LLM_PROVIDER=openrouter` switches back to OpenRouter entirely. Settings: `LLM_PROVIDER`, `LLM_MODEL`, `LLM_FALLBACK_MODEL`, `LLM_TIMEOUT_SECONDS` (default 90).
- **PHI redaction:** before any specialist note reaches the LLM, `redact_phi()` strips phone numbers, email addresses, calendar dates, and a curated list of common Arabic first names, replacing them with placeholders.
- **Prompt structure:** a fixed system prompt (identity, 10 hard rules, a "think before you write" method, and the exact JSON schema) plus a dynamically assembled user prompt: anonymized case header → domain scores with severity labels → strengths → differential-diagnosis hints (only injected when specialties overlap, e.g. autism + ADHD) → the specialist's 1–5 observation ratings, each next to its domain score with an agree/contradict verdict computed in code (unrated items marked) → redacted specialist notes → the 6 retrieved RAG documents.
- **Output contract:** a 10-field JSON object (`summary`, `differential_considerations`, `suggested_goals`, `intervention_plan`, `school_accommodations`, `home_program`, `suggested_referrals`, `strengths_summary`, `followup_goals`, `caveats`), validated with a Pydantic model before it's ever returned to the frontend.
- **Failure handling:** `temperature=0.15` for clinical consistency; any request failure, timeout, or schema-validation failure returns a safe, clearly-labeled fallback draft instead of a partial or malformed report.

---

## Roles & access control

| Role | What they see |
|---|---|
| **Parent** | Their registered children, assessment progress, and approved reports. |
| **Teacher** | All active cases, can contribute the school-based informant assessment. |
| **Specialist** | Full case list, clinical observation entry, AI draft generation, report editing and approval. |
| **Admin** | Everything a specialist sees, plus a full security audit trail (logins, session starts, LLM generations, approvals — with no raw PHI in the log payload). |

Authentication is JWT-based (30-minute access tokens, 7-day refresh tokens), stored client-side in `sessionStorage`. Server-side RBAC decorators lock sensitive endpoints (AI generation, clinical observations, report approval) to `specialist` / `admin` scopes.

---

## Security & privacy

- **Encryption at rest:** direct child identifiers and specialist clinical notes are encrypted column-by-column with Fernet symmetric encryption before being written to the database.
- **Password hashing:** Argon2id via `passlib`.
- **PHI minimization:** the redaction layer described above runs on every payload sent to the external LLM provider.
- **Audit trail:** a dedicated `audit_logs` table records logins, session starts, LLM draft generations (including which document IDs were retrieved), and report approvals — without embedding raw patient data in the log itself.
- **Secrets:** all credentials (OpenRouter API key, JWT signing secret, Fernet key, database password) are loaded from environment variables — see [`.env.example`](.env.example) and [`backend/.env.example`](backend/.env.example). None are hardcoded in source.

Full breakdown of what's implemented vs. deferred for production: [SECURITY.md](SECURITY.md).

---

## Tech stack

**Backend**
- FastAPI, SQLAlchemy, Pydantic
- PyJWT + Argon2 (`passlib`) for auth
- `cryptography` (Fernet) for PHI encryption
- Neon Postgres + pgvector (via `psycopg2`) and OpenRouter embeddings (`baai/bge-m3`) for the RAG pipeline
- `pyyaml` for the rules engine config
- `pytest` for the evaluator test suite

**Frontend**
- React 18 + TypeScript + Vite
- Tailwind CSS (RTL-first)
- `lucide-react` icons

**Infra**
- Docker Compose (PostgreSQL + pgvector, backend, frontend)
- SQLite for local (non-Docker) backend development

---

## Project structure

```
akhessai-platform/
├── backend/
│   ├── main.py              # FastAPI app, routes, auth
│   ├── config.py            # env-driven settings, secret loading
│   ├── models.py            # SQLAlchemy models (encrypted PHI columns)
│   ├── security.py          # password hashing, JWT, Fernet helpers
│   ├── seed.py               # demo data + credential seeding
│   ├── llm/
│   │   └── client.py         # prompt assembly + OpenRouter call
│   ├── rag/
│   │   ├── pipeline.py       # embeddings (OpenRouter) + search_guidelines (pgvector / in-memory)
│   │   ├── ingest.py         # idempotent loader into rag_documents + vector export
│   │   ├── schema.sql        # pgvector table + indexes
│   │   ├── evaluate.py       # Recall@6 / MRR gate; eval_set.jsonl, EVAL_RESULTS.md
│   │   └── validate_corpus.py, dedup_check.py, coverage_report.py, demand_report.py
│   ├── rag_data/
│   │   ├── documents/corpus.jsonl   # the 500-document Arabic guideline corpus (text + metadata)
│   │   ├── embeddings/*.jsonl       # versioned vectors per embedding model
│   │   ├── SOURCES.md               # every source page, document counts, licences
│   │   └── INTEGRATION.md           # how another backend (.NET) / app (Flutter) uses the data
│   ├── rules/
│   │   ├── evaluator.py      # scoring, triggering, severity, priority
│   │   ├── rules_config.yaml # all thresholds — no logic in YAML, only config
│   │   └── test_evaluator.py
│   └── questions/            # question bank + domain-tag resolver
├── frontend/
│   └── src/
│       ├── App.tsx           # role selection + shell
│       ├── pages/            # Dashboard, AssessmentFlow, ClinicianPortal
│       ├── components/       # QuestionRenderer, ErrorBoundary
│       └── locales/ar.json   # UI copy
├── docs/
│   └── clinical-assessment-framework.md
├── docker-compose.yml
├── .env.example
└── backend/.env.example
```

---

## Frontend architecture — how the React app is built

React 18 + TypeScript + Vite, no router, no state-management library. The whole app is one state machine held in a single root component, which is a deliberate choice for a POC this size — there's exactly one thing on screen at a time (login, or one of three pages), so a router/Redux layer would add indirection without adding capability.

### Entry point and shell

- [`frontend/src/main.tsx`](frontend/src/main.tsx) — mounts `<App />` into the DOM. Nothing else lives here; no providers, no router, no store.
- [`frontend/src/App.tsx`](frontend/src/App.tsx) — the whole shell:
  - `token` / `role` / `userEmail` state, hydrated once from `sessionStorage` on first render (`useState(() => sessionStorage.getItem("token"))`) so a page refresh doesn't log you out.
  - `if (!token)` gates **everything**: no router guard, no protected-route wrapper — the entire authenticated app literally does not render until `handleLogin` succeeds and sets `token`. See [Roles & access control](#roles--access-control) for why this matters.
  - `page` state (`"dashboard" | "assessment_flow" | "clinician_portal"`) is the de-facto router — `setPage(...)` is the only navigation primitive in the app. No URL ever changes; refreshing always lands back on the dashboard (by design — session state is server-side, not URL-encoded).
  - `handleLogin` calls `POST /auth/login` through [`apiFetch`](frontend/src/apiFetch.ts), stores the returned JWT pair in `sessionStorage` (not `localStorage` — cleared when the tab closes, smaller XSS persistence window).
  - `VITE_DEMO_MODE=true` renders 4 role buttons that just prefill the username field — it does **not** bypass the password check; see [`App.tsx:159`](frontend/src/App.tsx#L159).

### Pages (one per role-flow, not per URL)

| File | Used by | Responsibility |
|---|---|---|
| [`pages/Dashboard.tsx`](frontend/src/pages/Dashboard.tsx) | parent, teacher, admin | Case list + stats. For a parent: register a child (`POST /children`), see their sessions. Launches `assessment_flow` for a given `sessionId`. |
| [`pages/AssessmentFlow.tsx`](frontend/src/pages/AssessmentFlow.tsx) | parent, teacher | Pulls one question at a time from `GET /sessions/{id}/next-question`, renders it via `QuestionRenderer`, posts the answer to `POST /sessions/{id}/respond`, repeats until the backend reports `finished: true`. The adaptive sequencing logic lives entirely server-side ([`questions/resolver.py`](backend/questions/resolver.py)) — this component has no branching logic of its own, it just loops. |
| [`pages/ClinicianPortal.tsx`](frontend/src/pages/ClinicianPortal.tsx) | specialist, admin | The biggest page (735 lines): clinical observation form (10 rating-scale fields → `POST /sessions/{id}/observation`), triggers `POST /sessions/{id}/generate-report`, renders the AI draft with every field editable, and submits the specialist's final version to `POST /sessions/{id}/report/approve`. |

### Shared components

- [`components/QuestionRenderer.tsx`](frontend/src/components/QuestionRenderer.tsx) — renders a single question. Branches on the backend-provided `question.type` (`single_select` / `multi_select` / `likert`) and renders the matching control; has no knowledge of clinical content, domain tags, or scoring — purely a dumb renderer driven by the question-bank JSON shape the API returns.
- [`components/ErrorBoundary.tsx`](frontend/src/components/ErrorBoundary.tsx) — wraps each page (see `<ErrorBoundary>` in `App.tsx`) so a render-time exception in one page shows a fallback instead of blanking the whole app.
- [`apiFetch.ts`](frontend/src/apiFetch.ts) — a 15-line `fetch` wrapper. All API calls prefix with `/api` (not a full URL) — in production this is same-origin, resolved by the Vercel rewrite in [`frontend/vercel.json`](frontend/vercel.json); in local dev, Vite's dev-server proxy (or docker-compose networking) does the same job. **This is why the frontend never needs `VITE_API_URL` or CORS configuration in production** — it never makes a cross-origin request.
- [`locales/ar.json`](frontend/src/locales/ar.json) — UI copy. The app is Arabic-only / RTL-only by design (no i18n framework, no language switcher) — `dir="rtl"` is set globally, and every component is written RTL-first (`text-right`, flipped flex directions) rather than LTR-with-an-RTL-override.

### Styling & build tooling

- **Tailwind CSS** ([`tailwind.config.js`](frontend/tailwind.config.js)) — utility-first, no CSS modules, no styled-components. The `brand` color scale used throughout (`bg-brand-500`, `border-brand-200`, etc.) is a custom palette defined in the Tailwind config, not Tailwind's defaults.
- **Vite** ([`vite.config.ts`](frontend/vite.config.ts)) — dev server + production bundler. No SSR, no meta-framework (Next.js/Remix) — it's a plain client-rendered SPA, which matches the single-root-component architecture above.
- **TypeScript** ([`tsconfig.json`](frontend/tsconfig.json)) — strict mode on. Component props are typed inline (no shared `types.ts` — the prop surface between pages is intentionally small: `token`, `role`, `sessionId`, and a couple of callbacks).
- **Icons** — [`lucide-react`](https://lucide.dev/), tree-shaken per-icon imports (`import { LogOut, User } from "lucide-react"`).

---

## Backend integration guide

For a team integrating another service against this backend (a mobile app, an internal ops tool, a different frontend) — everything you need, with no secrets.

### Base URL and transport

- Production API: `https://backend-nine-bice-71.vercel.app` (no trailing slash on paths).
- Everything is JSON in, JSON out. No form-encoded endpoints, no file uploads in the current API surface.
- The backend sets `Cache-Control: no-store` and strict security headers on every response ([`main.py`](backend/main.py), the `security_headers` middleware) — don't rely on HTTP caching for any endpoint.
- CORS (`ALLOWED_ORIGINS`) only needs to include your origin if you're calling the API **directly from a browser**. Server-to-server integrations (no browser involved) aren't subject to CORS at all.

### Authentication flow

JWT, two-token pattern:

```
POST /auth/login
{ "username": "...", "password": "..." }

→ 200 { "access_token": "...", "refresh_token": "...", "token_type": "bearer", "role": "parent", "username": "..." }
```

- **Access token** — 30 minutes, put it on every subsequent request: `Authorization: Bearer <access_token>`.
- **Refresh token** — 7 days, exchange it for a new access token via `POST /auth/refresh` (`{ "refresh_token": "..." }`) once the access token expires. There is no token-revocation endpoint in this version — treat both tokens as sensitive for their full lifetime.
- **Registration** — `POST /auth/register` with `{ "username", "password", "role" }` is **only** open for `role: "parent"` or `role: "teacher"` (enforced server-side, see [`main.py`](backend/main.py) — `SELF_REGISTER_ROLES`). Requesting `specialist` or `admin` through this endpoint returns `403`.
- **Brute-force protection** — 5 failed login attempts per username locks that username out for 15 minutes, in-memory per server instance (`_FAILED_LOGINS` in `main.py`). A 429 is returned while locked.

### Roles and what they can call

Every endpoint except `/auth/login`, `/auth/register`, `/auth/refresh` requires a valid bearer token. Beyond that, role gates apply per-endpoint (see the full table in [API surface](#api-surface)):

| Role | Can call |
|---|---|
| `parent` | `POST /children`, `GET /children`, `GET /sessions`, answer questions while `current_informant == "parent"` |
| `teacher` | Answer questions while `current_informant == "teacher"` |
| `specialist` / `admin` | Clinical observation, report generation/approval, audit log (admin only on the audit log) |

A session has exactly one `current_informant` at a time (`parent` → `teacher` → `specialist`, enforced server-side — see `ROLE_INFORMANT_MAP` in [`main.py`](backend/main.py)). Posting an answer out of turn returns `403` with the expected informant named in the error.

### Session state machine

```
core_screener  →  specialized_screening  →  clinical_observation  →  (report generated)  →  (report approved)
   (parent)            (teacher)               (specialist)
```

Poll `GET /sessions/{id}` for `status` and `current_informant` to know what's next; `GET /sessions/{id}/next-question` returns `{"finished": true}` once a given informant has no more questions, which is the frontend's (and your integration's) signal to move to the next stage.

### Typical integration calls

```bash
# 1. Authenticate
curl -X POST https://backend-nine-bice-71.vercel.app/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"your_username","password":"your_password"}'

# 2. Everything else: same pattern, with the bearer token
curl https://backend-nine-bice-71.vercel.app/sessions \
  -H "Authorization: Bearer $ACCESS_TOKEN"

# 3. Adaptive question loop (see pages/AssessmentFlow.tsx for the reference client implementation)
curl https://backend-nine-bice-71.vercel.app/sessions/$SESSION_ID/next-question \
  -H "Authorization: Bearer $ACCESS_TOKEN"

curl -X POST https://backend-nine-bice-71.vercel.app/sessions/$SESSION_ID/respond \
  -H "Authorization: Bearer $ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"question_id":"...","selected_options":["..."]}'
```

### Error conventions

- `401` — missing/invalid/expired token.
- `403` — authenticated, but wrong role or wrong turn in the informant sequence.
- `404` — session/child/question not found, or not visible to your role.
- `422` — request body failed Pydantic validation (standard FastAPI shape: `{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}`).
- `429` — login brute-force lockout.
- Error messages for user-facing auth/validation failures are in Arabic (the product is Arabic-only) — don't pattern-match on message text, use the status code.

### What you will never get back

No raw PHI leaves the encryption boundary unexpectedly: child names/contact fields are Fernet-encrypted at rest and only decrypted for a caller with a legitimate relationship to that record (parent of that child, or specialist/admin). The audit log (`GET /audit-logs`, admin-only) records *that* an action happened, never the PHI payload itself — don't expect to reconstruct patient data from the audit trail.

### Reference implementation

The frontend in this repo **is** a complete reference client for this API — see [Frontend architecture](#frontend-architecture--how-the-react-app-is-built) above, particularly [`apiFetch.ts`](frontend/src/apiFetch.ts) for the request wrapper and [`pages/AssessmentFlow.tsx`](frontend/src/pages/AssessmentFlow.tsx) for the full next-question/respond loop.

---

## Setup & running locally

### Prerequisites
- Docker and Docker Compose, **or** Python 3.11+ and Node.js 18+ for a native setup.
- A [Cloudflare](https://dash.cloudflare.com) account ID and an API token with Workers AI access (report generation), and an [OpenRouter](https://openrouter.ai/keys) API key (RAG query embeddings). The rest of the app works without them.

### 1. Environment variables

```bash
cp .env.example .env
```

Fill in `.env` with your own values — it's gitignored and never committed:

```bash
python -c "import secrets; print(secrets.token_hex(32))"                                 # JWT_SECRET
python -c "import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"  # PHI_ENCRYPTION_KEY
```

### 2a. Run with Docker Compose

```bash
docker-compose up --build
```

Boots PostgreSQL with pgvector (`:5432`), backend (`:8000`), frontend (`:5173`). Load the RAG corpus once with `docker-compose exec backend python -m rag.ingest --init-schema`.

### 2b. Run natively (no Docker)

```bash
# Backend
cd backend
cp .env.example .env   # fill in the same secrets
python -m venv venv && venv\Scripts\activate      # Windows
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8001 --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

With the default SQLite `DATABASE_URL` (and no `RAG_DATABASE_URL`), the RAG pipeline automatically uses in-memory vector search — no extra configuration needed for local development.

### 3. Seed data

The backend auto-seeds demo credentials on first boot. To also populate synthetic clinical records:

```bash
docker-compose exec backend python seed.py
# or, natively:
python seed.py
```

### Deploying to production

For a Vercel deployment (frontend + backend as separate projects, Postgres instead of SQLite), see [DEPLOYMENT.md](DEPLOYMENT.md).

### 4. Demo accounts (local demos only)

There are no built-in passwords. For a local demo, set in `backend/.env`:

```
APP_ENV=development
SEED_DEMO_USERS=true
DEMO_PASSWORD=choose-a-12+-character-password
```

Then run `python seed.py` (or just start the server on an empty database). It creates `parent`, `teacher`, `specialist` and `admin`, all with your `DEMO_PASSWORD`. Set `VITE_DEMO_MODE=true` in the frontend to show role shortcuts that prefill the username. Never enable demo seeding on a deployment with real data.

---

## Demo flow (proof of concept)

One case moves through three roles: a **parent** registers a child and answers an adaptive questionnaire; a **teacher** adds school-environment answers; a **specialist** records a clinical observation and reviews deterministic severity scores, priority tier and parent/teacher discrepancy flags before an AI-drafted report is approved.
Screenshots of each role's flow (fictional data) are in [`docs/walkthrough`](docs/walkthrough/README.md).

---

## API surface

| Endpoint | Purpose |
|---|---|
| `POST /auth/login` | Username/password → JWT access + refresh tokens |
| `POST /auth/register` | Create a new user |
| `POST /auth/refresh` | Exchange a refresh token for a new access token |
| `GET /children` | List children visible to the current role |
| `GET /sessions` / `GET /sessions/{id}` | Assessment session state |
| `POST /sessions/{id}/respond` | Submit an answer to the current question |
| `GET /sessions/{id}/next-question` | Adaptive next-question resolution |
| `POST /sessions/{id}/observation` | Specialist clinical observation entry |
| `POST /sessions/{id}/generate-report` | Run evaluator → RAG → LLM and produce a draft |
| `GET /sessions/{id}/report` | Fetch the current draft/approved report |
| `POST /sessions/{id}/report/approve` | Specialist sign-off, locks the report |
| `GET /audit-logs` | Admin-only security audit trail |

Interactive docs are served by FastAPI at `/docs` (Swagger UI) once the backend is running.

---

## Disclaimers

> **Clinical disclaimer:** This platform is a decision-support tool, not an independent diagnostic instrument. Any AI-generated content is a draft requiring review, editing, and approval by a licensed clinical specialist.
>
> **Technical & privacy disclaimer:** This is a Proof of Concept. It is not currently certified for HIPAA, GDPR, or any national health authority standard. Do not use real patient data with this version — synthetic data only.

---

## Porting the assessment engine to another stack (.NET)

For a team building their **own backend (.NET) and their own mobile app (Flutter)**, not touching this project's server or database — this section tells you exactly what to take, where it lives in this repo, and what to do with it so you keep the logic **unchanged**, not rewritten.

### The short version

This repo's "intelligence" is three independent pieces, none of which are tied to FastAPI, SQLAlchemy, or Postgres. You can lift all three out, as-is, and run them as **one small standalone Python service** that your .NET backend calls over plain HTTP internally (on your own infrastructure, with no connection to this project's deployment). You are not reimplementing the logic in C# — you're keeping the exact same Python code and just removing everything around it that was specific to this repo (auth, DB models, FastAPI routes).

### What to take, file by file

| Take this file | What it is | What you strip out |
|---|---|---|
| [`backend/rules/rules_config.yaml`](backend/rules/rules_config.yaml) | The entire rule engine's configuration — every specialty threshold, severity band, priority condition, discrepancy delta. Plain YAML, zero Python-specific syntax. | Nothing — copy it verbatim. |
| [`backend/rules/evaluator.py`](backend/rules/evaluator.py) | The scoring algorithm (`evaluate_rules()`): weighted domain averages, specialty triggering, severity bands, cross-informant discrepancy, priority tier. | The `import models` line and the one helper `_get_child_age_months()` that reads `session.child_age_months` — replace `session` with any plain object/dict exposing `onboarding_specialties`, `age_band`, `child_age_months`, and replace each `models.Response` with any object exposing `.question_id`, `.selected_options`, `.informant`, `.points`. Nothing else touches a database. |
| [`backend/questions/bank.json`](backend/questions/bank.json) | The full question bank — every question's text, type, options, and the `points` value attached to each option. Plain JSON. | Nothing — copy it verbatim. This is also what you build your Flutter question-answering screens from directly (see field shapes below). |
| [`backend/questions/resolver.py`](backend/questions/resolver.py) | The adaptive next-question selection logic (`get_next_question()`) — which question to show next, given what's already answered. | Same as `evaluator.py`: only the `models` import and the plain-object substitution. |
| [`backend/rag/pipeline.py`](backend/rag/pipeline.py) | The embedding + retrieval logic. `SEED_DOCUMENTS` is loaded from [`backend/rag_data/documents/corpus.jsonl`](backend/rag_data/documents/corpus.jsonl) (the Arabic corpus). | The pgvector path (`_search_pgvector`) if you don't run Postgres — the in-memory path (`_search_in_memory`, used automatically when `RAG_DATABASE_URL` isn't Postgres) is self-contained and sufficient for this corpus size. |
| [`backend/llm/client.py`](backend/llm/client.py) | The exact system prompt (`_SYSTEM_TEMPLATE`), the user-prompt assembly (`build_prompt()`), the OpenRouter HTTP call, and the output JSON schema (`ReportDraftSchema`). | Nothing structural — this file has **zero database dependency already**, it's pure prompt-building + one `requests.post()` call. |

### What the .NET backend and the Flutter app actually need

Short answer to "is it just the two databases plus hosting?" — **almost**. Three kinds of things are needed:

1. **Data (two files, or one Postgres table):**
   - the text: [`backend/rag_data/documents/corpus.jsonl`](backend/rag_data/documents/corpus.jsonl) — 500 Arabic documents with their tags;
   - the vectors: [`backend/rag_data/embeddings/openrouter_baai_bge-m3.jsonl`](backend/rag_data/embeddings/openrouter_baai_bge-m3.jsonl) — one 1024-number vector per document, already computed, joined to the text on `doc_key`.

   Load both into Postgres + pgvector (`backend/rag/schema.sql`, one table `rag_documents`) **or** just read them into memory at startup — 500 × 1024 floats is about 2 MB and a full scan takes milliseconds. The documents never need to be embedded again unless the corpus changes.
2. **Two API calls at run time, from the .NET server only** (keys stay on the server, never in the Flutter app):
   - embed the **query** only (one short Arabic sentence per report) with `baai/bge-m3`, so it is comparable with the stored vectors — the stored vectors were made with this exact model, so a different embedding model cannot be swapped in without re-embedding all 500 documents;
   - one chat-completion call for the report itself (model and endpoint: see [LLM report generation](#llm-report-generation)).
3. **Logic to port to C# (the part that is more than hosting):** the scoring rules (`rules_config.yaml` + `evaluator.py`), the question order (`resolver.py`), the retrieval filter and ranking (filter by specialty / age band / elevated domains, cosine score + 0.05 for goals/strategy documents, top 6), and the report prompt (`_SYSTEM_TEMPLATE` and the JSON output keys in `llm/client.py`, copied word for word). The exact algorithm, the SQL and a 48-query test set to check the port against are in [`backend/rag_data/INTEGRATION.md`](backend/rag_data/INTEGRATION.md).

Flutter only talks to the .NET API (login, questions, answers, report) — it holds no model, no vectors and no keys. If porting the logic to C# is not wanted, the alternative is the small Python service described below, which the .NET backend calls over internal HTTP.

### Step by step: standing up your own copy of the engine

**1. New, empty folder, independent of this repo:**

```
engine/
  rules_config.yaml        # copied verbatim
  bank.json                 # copied verbatim
  corpus.jsonl              # copied verbatim (backend/rag_data/documents/)
  openrouter_baai_bge-m3.jsonl  # copied verbatim (backend/rag_data/embeddings/)
  evaluator.py               # copied, DB import stripped (see table above)
  resolver.py                 # copied, DB import stripped
  rag_pipeline.py              # copied, pgvector path removed, reads the two files above
  llm_client.py                 # copied as-is
  service.py                     # NEW — a ~30-line FastAPI (or even plain `http.server`) wrapper exposing 3 endpoints
```

**2. `service.py` — the only new code you write.** Three thin endpoints, each one calling straight into the code you just copied:

```python
from fastapi import FastAPI
from evaluator import evaluate_rules
from resolver import get_next_question
from rag_pipeline import rag_client
from llm_client import generate_report_draft

app = FastAPI()

@app.post("/engine/evaluate")
def evaluate(payload: dict):
    # payload: {"onboarding_specialties": [...], "age_band": "...", "child_age_months": int,
    #           "responses": [{"question_id": "...", "selected_options": [...], "informant": "...", "points": 0.0}, ...]}
    session = type("S", (), payload)()          # quick plain object, or write a real dataclass
    responses = [type("R", (), r)() for r in payload["responses"]]
    return evaluate_rules(session, responses)

@app.post("/engine/next-question")
def next_question(payload: dict):
    session = type("S", (), payload)()
    responses = [type("R", (), r)() for r in payload["responses"]]
    return get_next_question(session, responses) or {"finished": True}

@app.post("/engine/generate-report")
def generate_report(payload: dict):
    return generate_report_draft(**payload)
```

(Replace the quick `type(...)` object trick with proper `@dataclass` definitions once this is past a spike — it's here to show the DB coupling is genuinely that thin.)

**3. Install only what these files need** (a much smaller list than the full `requirements.txt`, because you're not running FastAPI auth, SQLAlchemy, or Postgres):

```
fastapi, uvicorn, pyyaml, pydantic, requests
```

No `torch` and no model weights: query embeddings come from the embeddings API and document vectors from the committed vectors file.

**4. Run it** (`uvicorn service:app --port 9000`) **on your own infrastructure** — a container next to your .NET backend, a separate internal service, whatever fits your deployment. Your .NET backend calls `http://localhost:9000/engine/...` (or wherever you deploy it) the same way it calls any other internal microservice — plain HTTP + JSON, nothing Python-specific leaks across that boundary.

### Who computes what, and where the `points` value comes from

One detail that's easy to miss: a submitted answer's `points` value (0–100) is **not** inside `bank.json`'s top-level structure per question — it's attached to each individual **option** (see the question shape in [Backend integration guide §4.3](#backend-integration-guide)). Your .NET backend is responsible for looking up `points` from the chosen option when a user answers a question, exactly like [`main.py`'s `submit_response`](backend/main.py) does, **before** calling `/engine/evaluate` — the engine itself only sums `points` values it's handed, it never re-derives them from the question bank.

### The embedding model, specifically

`baai/bge-m3` — multilingual, 1024 dimensions, strong on Arabic, chosen by a measured comparison on 48 Arabic queries ([`EVAL_RESULTS.md`](backend/rag/EVAL_RESULTS.md)). It is called through `POST https://openrouter.ai/api/v1/embeddings` with `Authorization: Bearer <OPENROUTER_API_KEY>`, which a .NET `HttpClient` can do directly — no Python needed for embeddings. Normalise the returned vector to length 1; the stored document vectors are already normalised, so cosine similarity is a dot product. If a fully offline setup is ever needed, `BAAI/bge-m3` is an open model that can be run locally (for example exported to ONNX), but it must be the same model, or all 500 document vectors have to be recomputed with the new one.

### The LLM call needs zero Python, by the way

[`llm/client.py`](backend/llm/client.py)'s `generate_report_draft()` is a single `POST` to Cloudflare Workers AI's OpenAI-compatible endpoint `https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1/chat/completions` with a JSON body (`model: "@cf/openai/gpt-oss-120b"`, `messages`, `temperature: 0.15`, `max_tokens: 4000`, `response_format: {"type": "json_object"}`) and a Bearer `CLOUDFLARE_API_TOKEN` header — see the exact request shape in the file. This part you genuinely can reimplement directly in C# with `HttpClient` if you'd rather not run it through the Python service at all; just copy `_SYSTEM_TEMPLATE` and the JSON schema fields verbatim (they're the actual clinical content — the 10 hard rules, the output contract) so the prompt behavior doesn't drift from what's already been tested.
