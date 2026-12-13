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
| 25 | A day with no routine logged is "unknown exposure", not "unused". | Treating gaps as non-use would invent evidence. |
| 26 | Factors with identical histories are reported as one group (a product, with its ingredients listed). | No method can separate ingredients that only ever occur together; naming one would be guessing. |
| 27 | A finding must pass both Benjamini–Hochberg (q = 0.35) and a rotation-based permutation test (≤ 0.50). The permutation value sets the confidence label. | Hundreds of correlated tests and streaky flares make a plain posterior threshold flag most users who have no trigger. Compared in `docs/BENCHMARK.md`. |
| 28 | Thresholds were chosen on simulator seed 11 and reported on seed 4242. | Reporting on the tuning data would overstate performance. |
| 29 | The regression layer is kept although the ablation shows almost no detection gain. | The brief asks for it, it provides adjusted effect sizes, and the benchmark says so openly. |
| 30 | Low-confidence findings are shown, labelled "a hunch". | Hiding them halves what the app can surface; the label is calibrated (see the benchmark table). |
| 31 | A factor listed as a suspect is never also listed as a helper. | One factor can look both ways at different lags, which is contradictory to show. |
| 32 | The Case Files page recomputes on each visit. | Takes well under a second per user and avoids a scheduler. |
| 33 | The demo data uses a seed picked so both planted patterns surface (10 of seeds 1–15 did). | A demo should demonstrate; accuracy claims come only from the benchmark. |
| 34 | Weather uses the day's maximum UV and temperature and mean humidity, not the reading at the moment of the visit. | A 7 a.m. reading would call every day low-UV, and the trigger engine needs a per-day value. |
| 35 | Location comes only from a city the user picks; the device's location is never requested. | Less personal data, and city-level weather is enough. |
| 36 | Weather with a missing air-quality reading is shown but not cached. | The next visit can fill it in. |
| 37 | Chat transcripts are never stored; the browser keeps the current session in memory and sends the last turns with each question. | The brief allows storing only with a delete option; not storing is simpler and more private. |
| 38 | A rule-based safety check runs on every chat message. Face or lip swelling and breathing trouble return a fixed urgent-care notice and the model is not called. | Safety advice must not depend on a model, or on there being a key. It is keyword matching and will miss phrasings; the system prompt is the second layer. |
| 39 | Chat context omits name, email, city and free-text notes. | The assistant doesn't need them, and they would leave the server for a third-party API. |
| 40 | The mock chat reply lists the patterns the real model would receive. | Makes the demo useful while being clearly labelled as not AI. |
| 41 | Simultaneous writes of the same day (weather, insight recompute, streak freezes) are caught and resolved; any other becomes a 409, not a 500. | Found during the page sweep: two requests could both try to insert. |
| 42 | After the build, a second recall improvement pass found no change worth adopting. | Every option traded false alarms for recall or added complexity for little gain; recorded in `docs/BENCHMARK.md`. |
| 43 | Round 2: `skin_type` became the list `skin_types` (migration 0002). "Not sure" and "Nothing I know of" are exclusive, enforced in the app and the API. | The brief asks for multi-select; the API shouldn't accept contradictions. |
| 44 | The stored concern values `aging` and `pores` are kept, shown as "Fine lines" and "Large pores". | No need to rewrite existing data for a label. |
| 45 | Typed dislikes are resolved when products are read, not when saved. | The user's own words are kept, and they benefit from later additions to the ingredient list. |
| 46 | Unknown ingredients now keep the label's "(common name)" in their display name. | "Azadirachta Indica (Neem)" must be findable by someone who types "neem". |
| 47 | "Nut oils" matches almond, argan, walnut, hazelnut, macadamia, peanut, cashew, pistachio and brazil nut names. Coconut is its own choice; shea is not included. | There is no single standard list; shea is rarely a cosmetic allergen. Not medical advice. |
| 48 | Browser checks run on ports 8010 and 5183 with their own database and build. | The owner's dev servers were running on 8000 and 5173; checks must never touch them or their data. |
| 49 | The owner's local database is backed up to `.tmp/` and migrated as each migration lands. | Their `--reload` server picks up new model code immediately and would fail against the old schema. |
| 50 | **Bug fixed:** migrations now run with SQLite foreign keys off, then check for broken references. | Migration 0002 rebuilds `users`; with enforcement on, that cascaded away every user's logs, shelf and findings. It happened to the owner's local database, which was restored from the backup taken just before (all row counts match). A test now fails if history does not survive a migration. |
| 51 | Typed and scanned products are shared by default; ones created before this change stay private. Who added a product is stored but never sent to the app, and the product outlives their account. | That is the point of a shared catalog, but nobody agreed to share what they typed earlier. The form says new products are shared. |
| 52 | The demo label used when there is no AI key is never shared, and cannot fill a shared product. | It is invented data; in the shared catalog it would mislead other people's trigger results. |
| 53 | A shared ingredient list is never overwritten. A user whose label differs gets a private copy and a stored suggestion. | One mistyped label must not change everyone's data, and each person's patterns should use their own label. |
| 54 | Search-as-you-type covers only Punica's catalog. Open Beauty Facts is asked when you press Search or Enter. | Open Beauty Facts does not allow search-as-you-type against their service. |
| 55 | Starter catalog: 166 products, names and categories only, no ingredients. Some names were checked by web search; the rest come from general knowledge of well-known lines. | As instructed, ingredient lists are never written from memory. Names should be spot-checked; a wrong one only means a search entry nobody picks. |
| 56 | Fuzzy search ignores accents, spaces and punctuation, tolerates small typos, then ranks equally good matches by how many shelves hold them. | Covers "ahaglow" / "aha glow" without loose matches on short words. |
| 57 | Only the most urgent milestone is announced (30 days, 7 days or expired). Paused products still remind; finished ones don't. Changing "opened on" restarts the milestones. | Adding an already-old product should send one message, not three. A paused jar still expires. |
| 58 | A notice is "claimed" in the database before it is sent, by the open app or the server job, so only one of them sends it. A failed push releases the claim. | Gives "at most once per product per milestone" across tabs, devices and retries. A consequence: it appears on whichever got there first. |
| 59 | The server job runs hourly and sends from 9am in each user's timezone. Patch-test days show in the bell only. | "Daily" has to mean the user's morning, not the server's. |
| 60 | Push subscriptions are accepted only for the browsers' own push services, over https. | The server posts to that address, so an arbitrary one would let a user make it call internal systems. |
| 61 | Logging out unsubscribes the browser from push. | The next person on a shared browser must not receive product names. |
| 62 | The service worker caches nothing. | It exists for notifications and installability; caching risks serving a stale app. Offline use is not a goal yet. |
| 63 | Local VAPID keys were generated into `backend/.env`; `VAPID_SUBJECT` is a placeholder. | The spec asked for local keys. A real contact address is the owner's to set, and needed before going live. |
| 64 | Up to 14 seeds are drawn one by one; larger counts show a five-seed cluster with the number. The big streak fruit holds 30 seeds and stays full after that. | Past about two weeks, individual seeds stop being countable. The number is always written too, so seeds are decorative for screen readers. |
| 65 | The logo, favicon and app icons share one set of shapes. App icons are PNGs rendered from `favicon.svg` and committed. | One mark everywhere. PNGs are needed for install prompts. |
| 66 | A jar's liquid level is the share of its after-opening period left; with no date it sits at 70%. Jars fade only within 30 days, and no further than 65%. | An empty or full jar would imply a date Punica doesn't know. The fade must stay readable. |
| 67 | **Bug fixed:** soft background shapes made phone pages wider than the screen. | The phone zoomed out to fit them. The browser check had missed it; it now compares against the device width. |
| 68 | Before publishing: the audit moved to `docs/`, and `backend/legacy_reference/` was deleted. This replaces decisions 1 and 3. | The old code is not part of the product. The originals are untouched in the two source folders, and it remains in git history. |
| 69 | Git history was scanned for secrets by pattern and by the actual values in local `.env` files: none found, so no keys were rotated. | The one match was an old `localhost` database address with no credentials. |
| 70 | `CORS_ORIGINS` (a JSON list) became `ALLOWED_ORIGINS` (comma-separated, trailing slashes ignored). | Easier to type into a hosting dashboard without breaking it. |
| 71 | After migrating PostgreSQL, row-level security is switched on for every table, with no policies. | Supabase can serve tables over a public web API; this stops that API reading them, including password hashes. The app connects as the table owner and is unaffected. |
| 72 | Migrations run in Render's start command, and the demo account is seeded from the owner's computer. | The free plan has no pre-deploy step and no shell. |
| 73 | The frontend waits 90 seconds for the API (was 30). | A sleeping free instance takes about a minute to wake. |
| 74 | The demo shelf has varied opened dates. | Every jar looked the same and the demo showed no reminders. Trigger data is unchanged. |
