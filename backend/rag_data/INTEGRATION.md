# Integration guide — running the whole flow in another backend (C#/.NET) and app (Flutter)

Everything needed to reproduce this platform's assessment → scoring → retrieval → report flow
outside this Python service, without changing its behaviour. Nothing here depends on Vercel; all AI
calls are plain HTTPS (embeddings: OpenRouter, report LLM: Cloudflare Workers AI).

**Who does what.** Flutter is only a client: it shows questions, posts answers, shows the report.
It holds no rules, no model, no vectors and no API keys. The .NET backend owns everything below:
the question flow, the scoring, the retrieval, the two AI calls, storage and approval.

```
Flutter ──HTTP──▶ .NET API
                   1. questions   bank.json + resolver           (section 2)
                   2. answers     option points → responses      (section 2)
                   3. scoring     rules_config.yaml + evaluator  (section 4)
                   4. retrieval   corpus + vectors + embeddings  (section 5)  ──▶ OpenRouter (query embedding)
                   5. report      system + user prompt           (section 6)  ──▶ Cloudflare Workers AI (LLM)
                   6. review      specialist edits and approves  (section 6.6)
```

## 1. What to copy

| Piece | File | Port how |
|---|---|---|
| Question bank | `backend/questions/bank.json` | copy as data (80 questions) |
| Question order | `backend/questions/resolver.py` (`get_next_question`, ~100 lines) | port to C# (section 2.3) |
| Scoring rules | `backend/rules/rules_config.yaml` | copy as data |
| Scoring algorithm | `backend/rules/evaluator.py` (`evaluate_rules`, ~270 lines) | port to C# (section 4) |
| Documents | `backend/rag_data/documents/corpus.jsonl` | copy as data (500 Arabic documents) |
| Document vectors | `backend/rag_data/embeddings/openrouter_baai_bge-m3.jsonl` | copy as data (1024-dim, normalised) |
| Retrieval | `backend/rag/pipeline.py` (`search_guidelines`, `build_report_query`, `cover_domains`) | port to C# or SQL (section 5) |
| Report prompt + output | `backend/llm/client.py` (`_SYSTEM_TEMPLATE`, `build_prompt`, `ReportDraftSchema`, `redact_phi`) | copy the Arabic text verbatim, port the assembly (section 6) |
| Domain names (Arabic) | `DOMAIN_TRANSLATIONS_AR` in `backend/rules/evaluator.py` | copy as data |

## 2. Questions

### 2.1 Question shape (`bank.json`, a JSON array)

```json
{
  "id": "q_core_01",                 // stable id; answers reference it
  "is_core": true,                   // core = asked regardless of active specialties
  "priority": 1,                     // 1 (most important) .. 3; the array is already in priority order
  "weight": 2.0,                     // weight of this question in its domains' averages
  "domain_tags": ["social_communication"],   // one or more of the 17 domains (section 4.1)
  "specialty_tags": ["autism"],      // non-core questions are asked only if one of these is active
  "age_bands": ["0-6", "6-18"],
  "informant": "parent",             // parent | teacher | specialist | any
  "type": "single_select",           // single_select (67) | likert_1_5 (12) | multi_select (1)
  "label_ar": "عندما تنادي على طفلك باسمه ...",
  "options": [ { "label_ar": "يلتفت دائمًا ويستجيب فورًا", "points": 0.0 }, ... ],
  "depends_on": { "question_id": "q_x", "answer_equals": ["..."] }   // optional
}
```

`points` is a **concern** score 0–100 (higher = more concern). 53 questions are for parents, 18 for
teachers, 9 for specialists.

### 2.2 Turning an answer into points (done by the backend, not the client)

The client sends `question_id` + the chosen option label(s). The backend looks the points up:
`single_select` / `likert_1_5` → the chosen option's `points`; `multi_select` → sum of the chosen
options' `points`, capped at 100. Store one response per (question, informant):
`question_id`, `selected_options`, `informant`, `points`. Answering the same question again overwrites it.

### 2.3 Which question comes next (`get_next_question`)

Walk `bank.json` in order and return the first question that passes all of:

1. `session.age_band ∈ q.age_bands` (age band from date of birth: under 6 years → `0-6`, else `6-18`);
2. `q.informant == session.current_informant` or `"any"`;
3. `q.is_core` **or** `q.specialty_tags ∩ session.active_specialties ≠ ∅`;
4. not answered yet;
5. `depends_on` satisfied (the referenced question was answered with one of `answer_equals`).

Cap per informant: parent 35, teacher 20, specialist 15 answers — at the cap, return "none".

### 2.4 Session states

After **every** answer: run the evaluator (section 4) and store its `active_specialties` on the
session (this is what makes specialty questions appear), then ask for the next question. If there is
none, advance: `parent` → `teacher` (status `specialized_screening`) → `specialist` (status
`clinical_observation`). Saving the clinical observation sets status `drafting`; approving the report
sets `completed`. Only the role matching `current_informant` may answer (otherwise HTTP 403).

The clinical observation form has ten items rated 1 (very poor) to 5 (excellent) — or left **unrated** — and
free-text notes. The API accepts `null` for an unrated item; it is stored as `0` (the columns are NOT NULL)
and returned as `null`. The ratings do **not** change the scores or levels (those stay fully rule-based);
they go into the report prompt next to the related domain's questionnaire score, with a verdict computed
in code (section 6.2), and the notes go in after PHI redaction.

## 3. Changing the questions

Questions are data, so adding, editing or removing one needs no code change, but keep these rules:

- **Keep `id`s stable**; never reuse an id for a different question (stored answers point to it).
- `domain_tags` must be among the 17 domains in section 4.1; a domain no question tags is never scored.
- Option `points` stay on the 0–100 concern scale (0 = no concern, 100 = maximum concern); for a
  4-option question the existing pattern is 0 / 33.3 / 66.6 / 100.
- `weight` changes that question's share of its domains' averages (1.0 normal, 2.0 key questions).
- `is_core: true` asks it for every child; otherwise set `specialty_tags` so it appears only after that
  specialty is selected at onboarding or triggered by earlier answers.
- Order in the array = order of asking within the filters; put important questions first.
- `depends_on` hides a follow-up question until a given answer is chosen.

What changes as a consequence: domain averages (and so specialties, severity and priority) for new
sessions; old sessions keep their stored points. If thresholds need retuning, change
`rules_config.yaml` (section 4), not the code. If a new question introduces a new
(domain, age band, informant) combination, run `python -m rag.coverage_report` to see whether the
corpus has enough documents for it. Check the bank with `python check_questions.py` and the scoring
with `pytest rules/`.

## 4. Scoring (`evaluate_rules`)

### 4.1 Domains and specialties (`rules_config.yaml → triggers`)

| Specialty | Domains | Average threshold | Any-domain threshold | Age gate |
|---|---|---|---|---|
| autism | social_communication, restricted_repetitive, pragmatic_language | 55 | 70 | — |
| adhd | attention, hyperactivity, impulsivity, executive_function | 60 | 75 | ≥ 48 months |
| speech_language | expressive_language, receptive_language, articulation, pragmatic_language | 50 | 65 | — |
| learning_disabilities | academic_skills, executive_function | 60 | 75 | 6–18 only |
| sensory_processing | sensory_reactivity, vestibular, proprioceptive | 55 | 70 | — |
| behavior_emotional | emotional_regulation, externalizing, internalizing | 55 | 70 | — |

(Always read the numbers from the YAML; this table is for orientation.)

### 4.2 Algorithm

1. For every response, for every domain in its question's `domain_tags`: add `(points, weight)` to that
   domain, overall and per informant.
2. Domain score = weighted average `Σ(points × weight) / Σ weight`, rounded to 2 decimals.
3. Active specialties = onboarding specialties ∪ every specialty whose age gate passes and whose
   domain average ≥ `threshold` **or** any one of its domains ≥ `any_domain_threshold`.
4. Severity level per domain from `severity_bands`: 1 (< 20), 2 (< 40), 3 (< 60), 4 (< 80), 5 (≤ 100),
   with the Arabic band name (`name_ar`) and the Arabic domain name (`domain_ar`).
5. Discrepancy: parent vs teacher score for the same domain differing by ≥ `threshold_delta` (25) →
   a flag (both scores, the difference, which informant is higher) with the Arabic rationale from
   `rationale_template_ar`.
6. Strengths: domains scoring at or below `strengths_threshold` (25).
7. Priority: **Priority 1** if any level-5 domain, ≥ 2 level-4 domains, or the safety flag (question
   `q_behavior_05` answered with ≥ 50 points);
   **Priority 2** if one level-4 domain, ≥ 2 level-3 domains, or a discrepancy; else **Priority 3**;
   plus an Arabic rationale listing the domains.

### 4.3 Output

```json
{ "domain_scores": {"attention": 74.2, ...},
  "severity_levels": {"attention": {"score": 74.2, "level": 4, "name_ar": "شديد", "domain_ar": "الانتباه والتركيز"}, ...},
  "active_specialties": ["adhd", ...],
  "discrepancies": [{"domain": "...", "domain_ar": "...", "parent_score": 70.0, "teacher_score": 40.0,
                     "delta": 30.0, "higher_informant": "parent", "rationale_ar": "..."}],
  "strengths": [{"domain": "...", "domain_ar": "...", "score": 12.5}],
  "priority_tier": "Priority 2",
  "priority_rationale_ar": "..." }
```

## 5. Retrieval (RAG)

### 5.1 Data

- `corpus.jsonl`: one document per line — `id`, `doc_key`, `title`, `content` (Arabic), `specialty_tag`,
  `domain_tag`, `age_band` (`0-6` / `6-18` / `any`), `category` (glossary / strategy / goals / referral),
  `audience`, `source_name`, `source_url`, `license`, `accessed_at`. See `README.md` and `SOURCES.md` here.
- `openrouter_baai_bge-m3.jsonl`: one line per document chunk — `doc_key`, `chunk_index`,
  `embedding_model`, `content_hash`, `embedding` (1024 floats, already L2-normalised). Join on `doc_key`.

Load both into Postgres + pgvector (`backend/rag/schema.sql`, table `rag_documents`), or into memory at
startup (500 × 1024 floats ≈ 2 MB; a full scan takes milliseconds). Documents are never re-embedded at
run time.

### 5.2 Embedding the query (OpenRouter, server side)

```
POST https://openrouter.ai/api/v1/embeddings
Authorization: Bearer <OPENROUTER_API_KEY>
{ "model": "baai/bge-m3", "input": ["أهداف وتوصيات وخطط علاجية لـ autism"] }
→ { "data": [ { "index": 0, "embedding": [ ...1024 floats... ] } ] }
```

L2-normalise the returned vector; cosine similarity is then a dot product. The model must stay
`baai/bge-m3` — a different model means re-embedding all documents.

### 5.3 Inputs (from the evaluator)

- `active_specialties` (section 4.3);
- `elevated_domains` = domains with `level ≥ 3`, **sorted by score, highest first**;
- `age_band` of the session;
- query text = `"أهداف وتوصيات وخطط علاجية لـ " + join(", ", active_specialties)` (`build_report_query`;
  the domain names are deliberately not added — measured, they pull definition documents in place of
  goals/strategy ones).

### 5.4 Algorithm (must stay identical)

1. Keep documents with `specialty_tag ∈ active_specialties`, `age_band ∈ {age_band, "any"}`, and —
   if `elevated_domains` is not empty — `domain_tag ∈ elevated_domains`.
2. `score = dot(query_vector, doc_vector) + (0.05 if category ∈ {goals, strategy} else 0)`.
3. Sort by score descending (ties: smaller `id` first). Keep the top **6**, or — when there are **two or
   more** elevated domains — keep the top **30** as a candidate pool for step 4.
4. **Domain coverage** (`cover_domains`, only with ≥ 2 elevated domains): go through `elevated_domains`
   in order (most severe first); for each, take its highest-scoring document from the pool, until 6 are
   taken; then fill the remaining slots from the pool by score. Return the 6 in score order.
5. Pass the 6 documents (title, category, content) to the prompt (section 6.2).

Step 4 makes sure every elevated domain gets at least one document: over 101 simulated report profiles,
cases with every elevated domain covered rose from 89% to 96% (from 68% to 95% with three elevated
domains), with no change on the 48-query evaluation set.

With pgvector, steps 1–3 are one query (`_VECTOR_SQL` in `pipeline.py`):

```sql
SELECT doc_id, title, specialty_tag, domain_tag, age_band, category, content, score FROM (
  SELECT DISTINCT ON (doc_key) doc_key, doc_id, title, specialty_tag, domain_tag, age_band, category, content,
         (1 - (embedding <=> :q::vector)) + CASE WHEN category IN ('goals','strategy') THEN 0.05 ELSE 0 END AS score
  FROM rag_documents
  WHERE embedding_model = 'openrouter:baai/bge-m3'
    AND specialty_tag = ANY(:specialties)
    AND age_band IN (:age_band, 'any')
    AND (cardinality(:domains) = 0 OR domain_tag = ANY(:domains))
  ORDER BY doc_key, score DESC, chunk_index
) best ORDER BY score DESC, doc_id LIMIT :pool;     -- :pool = 6, or 30 with ≥ 2 domains
```

Fallbacks used here (optional in a port): if the embeddings call fails, Postgres Arabic full-text
search; if the database is unreachable, the in-memory scan over the two files.

### 5.5 Updating the corpus

When the corpus changes in this repository, both files change together; upsert rows keyed by
`doc_key` + `chunk_index`. The Python loader can do it against any Postgres:
`RAG_DATABASE_URL=... python -m rag.ingest --init-schema`.

## 6. The report

### 6.1 System prompt

Copy `_SYSTEM_TEMPLATE` from `backend/llm/client.py` **verbatim** (Arabic). It holds the role, 10 hard
rules (no standalone diagnosis; no invented numbers; "needs more information" instead of guessing;
differential analysis; strengths; recommendations, goals and referrals only for level ≥ 3 domains; no
assumed country or institution; Arabic only, no English terms or acronyms; intervention-plan keys are the
needed therapy specialties; use the observation verdicts and state every «متعارض» item), a step-by-step method, and the JSON output schema.

### 6.2 User prompt (`build_prompt`)

Assemble, in this order, with the same Arabic headings as `build_prompt`:

1. case header: anonymised reference `CASE_` + first 8 characters of the child id, age band, gender
   (ذكر / أنثى), active specialties, priority tier and Arabic rationale;
2. one line per domain: `• {domain_ar}: {score}/100 — {name_ar} (Level {level})`;
3. the intervention intensity line for the highest level (`_SEVERITY_GUIDANCE`, levels 1–5);
4. strengths (`• {domain_ar}: {score}/100`), or the fixed "no clear strengths" sentence;
5. a differential-diagnosis hint when specialties overlap (`_DIFFERENTIAL_HINTS`, e.g. autism + adhd);
6. the specialist's direct observation (`format_observation`): one line per item — Arabic label, rating
   `n/5` with its Arabic word or «لم يُقيَّم», the related domain's questionnaire score and level, and a
   verdict computed in code: rating 1–2 with domain level ≥ 3, or 4–5 with level ≤ 2 → «متوافق» (agrees);
   4–5 with level ≥ 3, or 1–2 with level ≤ 2 → «متعارض» (contradicts); 3 → «متوسط» (neutral). Items map to
   domains: eye contact, response to name, joint attention, social reciprocity → social_communication;
   expressive / receptive language, attention, hyperactivity, sensory tolerance, emotional control → the
   domain of the same name (`OBSERVATION_LABELS_AR`);
7. the specialist's notes after `redact_phi` (phone numbers, e-mails, dates and a list of common Arabic
   first names are replaced by placeholders);
8. the 6 retrieved documents: `[وثيقة n] {title} ({category})` + content;
9. the closing instruction to answer with JSON only.

### 6.3 The LLM call (server side)

```
POST https://api.cloudflare.com/client/v4/accounts/<CLOUDFLARE_ACCOUNT_ID>/ai/v1/chat/completions
Authorization: Bearer <CLOUDFLARE_API_TOKEN>
{ "model": "@cf/openai/gpt-oss-120b",
  "messages": [ {"role": "system", "content": <system prompt>}, {"role": "user", "content": <user prompt>} ],
  "temperature": 0.15, "max_tokens": 4000, "response_format": { "type": "json_object" } }
→ choices[0].message.content = the JSON report (OpenAI-compatible response)
```

Timeout 90 s. If the call fails or the output fails validation, retry once with
`@cf/mistralai/mistral-small-3.1-24b-instruct`, then (optional) `google/gemini-2.5-flash` on
`https://openrouter.ai/api/v1/chat/completions` with the OpenRouter key. Strip a surrounding
```` ```json ```` fence before parsing.

### 6.4 Output contract (`ReportDraftSchema`) — validate before storing

| Key | Type |
|---|---|
| `summary` | string |
| `differential_considerations` | string[] |
| `suggested_goals` | string[] (measurable goals) |
| `intervention_plan` | object: therapy specialty (Arabic) → string[] |
| `school_accommodations` | string[] |
| `home_program` | string[] |
| `suggested_referrals` | string[] |
| `strengths_summary` | string |
| `followup_goals` | string[] |
| `caveats` | string[] |

### 6.5 When everything fails

Return the fixed Arabic fallback draft from `generate_report_draft` (all 10 keys, telling the specialist
to write the sections manually) — never a partial or unvalidated report.

### 6.6 Storing, review, approval

Store the draft together with the evaluator output (scores, levels, priority, discrepancies, strengths)
and log the 6 retrieved document ids for audit. The specialist edits any field and approves; only then is
the report official (`report.status = approved`, session `completed`). Parents see approved reports only.

## 7. Keys and hosting

| Key | Used for | Where |
|---|---|---|
| `OPENROUTER_API_KEY` | query embedding (`baai/bge-m3`) | .NET server only |
| `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | report LLM | .NET server only |

Never ship a key inside the Flutter app. Data: either Postgres + pgvector (recommended) or the two files
in memory. No GPU, no model weights.

## 8. Checking the port

- **Retrieval:** `backend/rag/eval_set.jsonl` has 48 Arabic queries with the expected `doc_key`s; run them
  through the port and compare with `backend/rag/eval_baseline.json` (current reference: Precision@6
  0.809, MRR 0.932, Recall@6 0.847; `python -m rag.evaluate`). `python -m rag.parity_check` prints the
  expected top 6 for sample inputs.
- **Scoring:** feed the same answers to both implementations and compare the evaluator output field by
  field; `backend/rules/test_evaluator.py` lists the reference cases.
- **End to end:** parent → teacher → specialist → report for one case per specialty; the report must
  validate against section 6.4 and its referrals must map to level ≥ 3 domains.
