# Decisions

Choices made during the unattended build, with reasons.

| # | Decision | Reason |
|---|----------|--------|
| 1 | `GLOWGUIDE_AUDIT.md` is kept at the repo root and committed. | It is the record of the starting state; it holds no secrets. |
| 2 | Git uses the machine's existing global identity. | Already configured; nothing to invent. |
| 3 | All Mongo and first-sketch code goes to `backend/legacy_reference/`; only the four JSON files go to `backend/data/`. | The brief says not to migrate Mongo code as-is. |
| 4 | `framer-motion` pinned to major 11. | Newer majors exist; 11 is a settled API for React 18. |
| 5 | Old `.env` values (including its `DB_NAME`) were not copied; old MongoDB data is not imported. | MongoDB is dropped. The old file is untouched if the data is ever wanted. |
| 6 | `.gitattributes` forces LF line endings. | Consistent files across machines. |
| 7 | Added `users.routine_time`, `users.onboarded_at`, `daily_logs.checked_in_at`, `trigger_findings.kind/score/is_current` and two cache tables to the model in the brief. | Needed for onboarding state, honest streaks (face-map or weather rows are not check-ins), helpers, ranking and caching. |
| 8 | `PUT /logs` replaces the whole day; `PUT /profile` changes only the fields sent. | A check-in form always holds the whole day; onboarding and settings each hold part of a profile. |
| 9 | Streak and freezes are replayed from history on each read; `streak_freezes` and the balance are a stored copy. | Editing a past day can never leave them stale. Side effect: back-filling a day does restore a streak. |
| 10 | If `JWT_SECRET` is unset the server uses a temporary random secret and warns. Setup writes a random one to `backend/.env`. | Never a hard-coded default secret. |
| 11 | No login rate limiting yet. | Local app; listed as a limitation. |
| 12 | The seed has 142 ingredients. Comedogenic ratings are filled only where commonly cited and left null otherwise. | These ratings come from older, contested tests; the app treats them as hints only. |
| 13 | Fuzzy matching needs 8+ characters, the same first letter and the same digits, with Levenshtein similarity ≥ 0.83. | Prevents merging different substances (e.g. ceteareth-20 vs -12). |
| 14 | `compatibility_rules.json` was rewritten as class-level rules. The legacy "safe pair" list was dropped; BPO + retinoid is "medium"; vitamin C + niacinamide is no longer flagged. | Follows the brief; the legacy name-pair file could not match AHA/BHA classes. The original is still in the old folder and in git history (Phase 1). |
| 15 | Conflicts are only flagged between two different products, softened one level if one is rinse-off. | A single formula combining actives is deliberate. |
| 16 | Shelf routes are `/shelf`; product creation and search stay under `/products`. | Clear split between the shared catalogue and a user's own shelf. |
| 17 | Saving a check-in with no environment chips stores "none" (`[]`). Food, mood, digestion, exercise and alcohol stay "not logged" if untouched. | The environment list is a "tick what happened" checklist; without this, the engine would only ever see the days something happened. |
| 18 | Onboarding gained an optional allergies step. | The shelf flags allergies, so there must be a place to enter them. |
| 19 | Sunscreen is listed only in the morning routine; all other active products appear in both. | The data model has no per-product slot preference. |
| 20 | The Anthropic provider uses the official SDK with `claude-opus-5-5` (override with `ANTHROPIC_MODEL`) and server-side refusal fallbacks. | A skin question that trips a safety classifier by mistake should still get an answer. Remove the `fallbacks` argument to turn this off. |
| 21 | The Gemini provider calls the REST `generateContent` endpoint with `gemini-3.8-flash` (override with `GEMINI_MODEL`). | One small `httpx` call needs no extra dependency. Neither real provider has been run against a live key. |
| 22 | The label parser drops everything before "INGREDIENTS:" and "(Code F.I.L. …)" batch codes. | OCR and database text often include marketing copy that would otherwise become fake ingredients. |
| 23 | Removing a product from the shelf keeps its past routine logs. | Deleting history would silently change what the trigger engine learns from. |
| 24 | A scanned label only fills an editable text box; nothing is saved until the user confirms. Sample text from the mock provider is marked as not being their label. | OCR errors, and demo text, must not enter someone's data unnoticed. |
