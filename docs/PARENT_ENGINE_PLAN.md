# Implementation plan — parent-only assessment engine

Status: **agreed, not started** (decisions taken with the product owner on 2026-11-28).
Start the next session by reading this file end to end, then follow the phases in order.

## 0. Working rules for whoever implements this

- Reply to the product owner in **plain Egyptian/MSA Arabic**, no English words mixed into sentences.
- **One branch only:** commit and push directly to `master`; never create branches or PRs.
- No `Co-Authored-By` / "Generated with" lines in commits.
- **Vercel free plan has a daily deployment limit.** Every push to `master` deploys (each project only
  when its own folder changed: `ignoreCommand` in `backend/vercel.json` and `frontend/vercel.json`).
  Batch work into **few pushes** (target: one push per phase group, see section 10).
- Never create, reset or modify the production user accounts; never DROP/ALTER production tables.
  Every change in this plan is designed to need **no schema migration**.
- Secrets live only in `backend/.env` (gitignored): `OPENROUTER_API_KEY` (embeddings),
  `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` (report LLM), `RAG_DATABASE_URL` (Neon, RAG table only),
  `DEMO_PASSWORD` (local test users only). Never print or commit them.
- Local end-to-end testing: run the backend with `APP_ENV=development`, `SEED_DEMO_USERS=true`,
  `DATABASE_URL=sqlite:///<temp file>` (a throwaway app DB) and the `.env` above (RAG from Neon, LLM on
  Cloudflare); run the frontend with `npm --prefix frontend run dev` (Vite proxies `/api` to
  `localhost:8001`). The dev JWT/PHI keys are regenerated on every start: log out and in again after a
  restart. Never log in to the production site with real passwords.

## 1. What was decided

| Topic | Decision |
|---|---|
| Who answers | **Parent only.** The teacher role is removed from the assessment flow and from self-registration. Existing teacher accounts are left untouched. |
| Questions | The 15 questions in `backend/questions/parent_v2/source_questions.json` (copied verbatim from the product's API, with its GUIDs). Work with these only; do not add questions. |
| Old engine | **Replaced entirely.** `rules/evaluator.py`, `rules/rules_config.yaml`, `questions/bank.json`, `questions/resolver.py` stop being used by the flow. Build a new engine for the new questions. |
| Engine output | **Indicators with evidence strength** per specialty, not 0–100 severity levels: none / «مؤشر يحتاج متابعة» / «مؤشر واضح», each with a written reason. |
| «اضطرابات التواصل» | Same thing as autism for now (maps to autism). |
| «التأهيل», «تعديل السلوك» | Keep them as they are in the question. «تعديل السلوك» maps to behaviour; «التأهيل» activates nothing and is reported as a stated family need. |
| Milestones (sitting, crawling, walking, first word, first sentence) | Free text; the **LLM reads it** in the report. The engine does not score it. |
| Post-birth conditions | Seizures and oxygen deficiency are **risk factors**: they raise the priority and add a medical referral; they do not activate a specialty by themselves. |
| Age | From the child's date of birth (already captured at child registration, `Child.dob`); a new age question in the app is also acceptable. `0-6` if under 6 years, else `6-18`. |
| When the report is made | **Automatically after the parent finishes**, before any specialist input. |
| Who sees it | **The same report** goes to the parent and the specialist, labelled «تقرير مبدئي». |
| Report language | Plain Arabic a parent can read **and** professional enough for the specialist; framed as «مؤشرات تستدعي التقييم», never a diagnosis; reassuring tone. |
| Specialist input | The specialist adds notes / observation ratings **saved next to the report** (no regeneration). The parent sees the specialist's notes **only after the specialist approves them**. |
| Privacy | School **name** never goes to the LLM; grade and free-text notes do, after `redact_phi`. |
| Conditions with too few documents | **Write source-based documents for the gaps** before enabling them (corpus goes slightly above 500). |
| Where | Build it here in Python, then document the port for the .NET team (update `backend/rag_data/INTEGRATION.md`). |

## 2. The questions (source of truth)

File: `backend/questions/parent_v2/source_questions.json` (the product API response). 15 questions in 3
stages; types: `OpenText` ×8, `MultiChoice` ×4, `Scale` ×2, `SingleChoice` ×1.

| Stage | Question (id prefix) | Type | Used for |
|---|---|---|---|
| 1 | ما هو التاريخ الطبي؟ (`b286e40a`) | MultiChoice | **current concerns** (options are symptoms) — engine |
| 1 | هل يذهب طفلك إلى المدرسة؟ (`a59f3ed0`) | SingleChoice | context; gates the school accommodations section |
| 1 | ما هو اسم المدرسة؟ (`7dc667c1`) | OpenText | **stored only, never sent to the LLM** |
| 1 | في اي صف الدراسي؟ (`12ae9c54`) | OpenText | LLM context |
| 1 | هل واجه أيًا من الحالات التالية بعد الولادة؟ (`0b9e7c53`) | MultiChoice | **risk factors** — engine |
| 1 | متى اكتسب طفلك مهارة الجلوس / الحبو / المشي / نطق أول كلمة / أول جملة (`654f7cb7`, `e2870d77`, `8838b5b1`, `f10f0123`, `e62bbe44`) | OpenText ×5 | LLM context (milestones) |
| 2 | هل يستجيب طفلك عند مناداة اسمه؟ (`fce43b22`) | Scale | engine (autism) |
| 2 | هل يحافظ على التواصل البصري؟ (`26b9548c`) | Scale | engine (autism) |
| 3 | هل عندك شك في التشخيص؟ (`14fb86ea`) | MultiChoice | **parent suspicion** — engine |
| 3 | ما أكثر المهارات التي يتميز بها طفلك؟ (`7ecc62fd`) | MultiChoice | strengths |
| 3 | هل ترغب في إضافة أي ملاحظات أخرى عن طفلك؟ (`9a449052`) | OpenText | LLM context (redacted) |

Answers arrive as **option ids** (GUIDs) for choice questions and as text for `OpenText`. Map by option
**id**, with a fallback match on the exact `optionText` in case the product regenerates ids. Note the Scale
options come in a shuffled order — score by option, never by position.

## 3. The new engine (`backend/rules/parent_engine.py` + `backend/rules/parent_rules.yaml`)

Pure function, no DB access, so it ports 1:1 to C#:

```
evaluate_parent(answers: {question_id: [option_id] | text}, age_band: "0-6"|"6-18") -> {
  "indicators": { "<specialty>": {"strength": "clear"|"watch", "domains": [...],
                                  "sources": ["concern", "suspicion", "scale"], "reasons_ar": [...]} },
  "active_specialties": [...],            # every specialty with an indicator
  "elevated_domains": [...],              # domains of "clear" first, then "watch"
  "risk_factors": [{"key": "seizures", "label_ar": "تشنجات"}, ...],
  "priority_tier": "Priority 1"|"Priority 2"|"Priority 3", "priority_rationale_ar": "...",
  "strengths": ["الموسيقى", ...], "family_needs": ["التأهيل"] , "scale": {"response_to_name": 66, ...}
}
```

### 3.1 Option → specialty / domain map (put this in `parent_rules.yaml`, keyed by option id)

| Source | Option (`optionText`) | Specialty | Domain |
|---|---|---|---|
| concerns `b286e40a` | سلوكيات اندفاعية | adhd | impulsivity |
| | يواجه صعوبة في التركيز | adhd | attention |
| | يجد صعوبة في التواصل | autism | social_communication |
| | لا يستجيب عند مناداته | autism | social_communication |
| | يتأخر في الكلام | speech_language | expressive_language |
| | نوبات غضب متكررة | behavior_emotional | emotional_regulation |
| suspicion `14fb86ea` | اضطراب فرط الحركة ونقص الانتباه | adhd | attention |
| | اضطرابات التواصل | autism | social_communication |
| | تأخر التخاطب | speech_language | expressive_language |
| | مزاج سيء | behavior_emotional | internalizing |
| | الوسواس القهري | behavior_emotional | internalizing |
| | مشاكل الغضب | behavior_emotional | emotional_regulation |
| | تعديل السلوك | behavior_emotional | externalizing |
| | التكامل الحسي | sensory_processing | sensory_reactivity |
| | صعوبات التعلم | learning_disabilities | academic_skills |
| | التأهيل | — (family need only) | — |
| scale `fce43b22`, `26b9548c` | دائماً 0 · أحياناً 33 · نادراً 66 · لا أبداً / لا يستجيب عند مناداته 100 | autism | social_communication |
| post-birth `0b9e7c53` | تشنجات, نقص في الأكسجين | risk factor (priority + medical referral) | — |
| | ارتفاع الصفراء, مشاكل صحية أخرى | context only (reported) | — |
| | لا يوجد | — | — |

### 3.2 Evidence strength (per specialty)

Count **independent sources** that support the specialty: (1) a concern option, (2) a suspicion option,
(3) the Scale questions (only autism: counts when any Scale answer ≥ 66). Several options from the same
source count once.

- 0 sources → no indicator (specialty not active).
- 1 source → `watch` «مؤشر يحتاج متابعة».
- ≥ 2 sources → `clear` «مؤشر واضح».

Each indicator carries Arabic reasons, e.g. «ذكر الوالد صعوبة التركيز» + «يشك الوالد في فرط الحركة».
Known, accepted limitation (state it in the report caveats): sensory, learning disabilities and
internalizing can only come from the suspicion question, so they reach `watch` at most.

### 3.3 Priority

- **Priority 1 (عاجلة):** a risk factor (seizures or oxygen deficiency), or ≥ 2 `clear` indicators.
- **Priority 2 (متوسطة):** exactly 1 `clear` indicator.
- **Priority 3 (عادية):** only `watch` indicators, or none.

`priority_rationale_ar` lists the reasons in Arabic. Put all thresholds in `parent_rules.yaml`.

### 3.4 Tests (`backend/rules/test_parent_engine.py`)

One test per mapped option; strength counting (same source twice = 1); scale scoring incl. shuffled
order; priority cases; id→text fallback; unknown option ids ignored; empty answers → Priority 3, no
indicators. Plus 6 personas (autism-like, ADHD-like, speech delay, behaviour, sensory suspicion only,
seizures + speech delay) with expected output.

## 4. RAG coverage for these questions (do before enabling)

1. Script: for every (specialty, domain) in 3.1 × age band (`0-6`, `6-18`) count corpus documents with
   that `specialty_tag`, `domain_tag`, `age_band ∈ {band, any}` and audience `parent` or `all`, split by
   category (`goals`/`strategy` vs others). Reuse `rag.coverage_report` helpers.
2. Threshold: at least 6 documents, of which at least 3 `goals`/`strategy`. Known thin cells to check
   first: OCD/internalizing 0-6, sensory_reactivity 6-18 parent, academic_skills 0-6 parent,
   externalizing 0-6 parent.
3. Write source-based documents for every gap with the usual batch process (live source, original
   Arabic, `validate_corpus`, `dedup_check`, `evaluate --check`, `ingest` to Neon; see
   `backend/rag/EVAL_RESULTS.md` for the process and `backend/rag_data/SOURCES.md` for usable sources).
   Commit directly to `master`.
4. Retrieval stays as it is (`search_guidelines` + `cover_domains`): specialties = `active_specialties`,
   domains = `elevated_domains` (clear first), age band from the child. Query =
   `build_report_query(active_specialties)`.
5. Add the indicator cases as a small retrieval check (top-6 contains ≥ 1 document per active domain).

## 5. Backend changes (`backend/main.py`, no schema changes)

1. **Question loading:** a loader for `parent_v2/source_questions.json` (stage, orderIndex, type, options);
   `GET /sessions/{id}/next-question` returns the next unanswered question in stage → orderIndex order.
   `ما هو اسم المدرسة؟` and `في اي صف الدراسي؟` are shown only if «هل يذهب طفلك إلى المدرسة؟» = «نعم».
   Required questions must be answered; optional ones can be skipped (accept an explicit skip).
2. **Answers:** `POST /sessions/{id}/respond` accepts `{question_id, option_ids: [...]}` or
   `{question_id, text: "..."}`; store in the existing `Response` table (`selected_options` = option ids
   or `[text]`, `points` = scale points or 0, `informant` = "parent").
3. **Flow:** parent only. When the last question is answered: run `evaluate_parent`, set session status
   `drafting`, and generate the report (allow the parent role to call `generate-report` for their own
   child's session once, or generate inside the final `respond`; the LLM call takes ~20–30 s, within the
   function limit). Store the engine output in `DraftReport.domain_scores` (JSON) and
   `priority_tier`/`priority_rationale`.
4. **Teacher removal:** `SELF_REGISTER_ROLES = {"parent"}`; drop the teacher stage from the flow and
   `ROLE_INFORMANT_MAP`; keep existing teacher users untouched (they just have nothing to do).
5. **Report access:** parent can read the report of their own child as soon as it exists (labelled
   preliminary); specialist sees all. Specialist notes / observation ratings: saved via the existing
   observation endpoint; `report/approve` now means "the specialist's notes are approved" — only then are
   the notes included in what the parent's `GET /report` returns.
6. Remove the old engine from the request path (`evaluate_rules`, `get_next_question`); delete the old
   files only after the new flow passes all tests (git keeps history).

## 6. Report prompt changes (`backend/llm/client.py`)

- New user-prompt sections, in order: case header (age band, gender, «تقرير مبدئي»), **indicators** with
  strength and reasons, risk factors, current concerns, parent suspicions, the two Scale answers in words,
  milestones (raw text, with the instruction to judge delays against the child's age and to say when the
  text is unclear), school attendance + grade (never the school name), strengths, family needs
  («التأهيل»), parent notes (redacted), the 6 retrieved documents.
- Rules to keep: no diagnosis, no invented numbers, Arabic only, no assumed country, plan keys = needed
  therapies, plans/goals/referrals only for **active indicators** (replaces "level ≥ 3"), `watch`
  indicators get "monitor / assess" wording, not a treatment plan; school accommodations only if the child
  attends school; a risk factor always adds a medical referral; caveats must state that this is a
  parent-only preliminary screen and list the limits in 3.2.
- Tone: plain Arabic for a parent, still precise for a specialist; reassuring; no alarming wording.
- Keep the 10-field output schema (`ReportDraftSchema`) so the UI and the .NET port stay simple.
- Remove the observation-rating section from the prompt path of the initial report (ratings are added
  later and saved next to the report, not regenerated).

## 7. Frontend changes (`frontend/src`)

- `AssessmentFlow.tsx` / `QuestionRenderer.tsx`: render `SingleChoice`, `MultiChoice`, `Scale` (as a
  single choice in a fixed order: دائماً · أحياناً · نادراً · لا أبداً), `OpenText` (textarea), required
  vs optional, the school-question condition.
- Registration and role selection: no teacher option.
- Parent dashboard: show the preliminary report when ready (with the «تقرير مبدئي» label) and the
  specialist's notes once approved.
- `ClinicianPortal.tsx`: show indicators (strength + reasons + risk factors) instead of 0–100 domain
  scores; notes/ratings form saves next to the report; approve button = approve notes for the parent.

## 8. Verification

- Unit tests (engine, prompt assembly, API with a temp SQLite DB) — all must pass.
- `python -m rag.evaluate --check` must not regress after any corpus additions.
- End-to-end locally: the 6 personas through the API (parent answers → report), then one persona in the
  browser UI as parent and as specialist. Check every report: indicators match the engine, referrals map
  to active indicators, no school name in the prompt, risk factor → medical referral, Arabic only.

## 9. .NET port documentation

Update `backend/rag_data/INTEGRATION.md`: replace sections 2–4 (old bank/resolver/evaluator) with the new
question file, answer format, `evaluate_parent` algorithm and `parent_rules.yaml`; update section 6
(prompt sections). Keep sections 5 (retrieval) and 7–8.

## 10. Order of work and pushes (to stay under the Vercel limit)

| Push | Contents |
|---|---|
| 1 | Engine + rules YAML + tests (backend only) |
| 2 | Corpus gap documents (backend data) — may be 1–2 pushes |
| 3 | Backend flow, teacher removal, prompt, API tests |
| 4 | Frontend changes |
| 5 | INTEGRATION.md + README |

After the Vercel limit resets, redeploy the latest commit of both projects if a push was rate-limited.

## 11. Open points to confirm with the product owner when reached

- Whether the product app sends option **ids** or texts (the plan supports both).
- Exact wording/order of the Scale options in the app (scoring is by option, so order does not matter).
- Whether a new age question will be added to the app or the child's date of birth is always present.
