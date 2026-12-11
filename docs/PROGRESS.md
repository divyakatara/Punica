# Progress

## Phases
- [x] Phase 0 — Secure the project
- [x] Phase 1 — Migrate and rename
- [x] Phase 2 — Backend foundation
- [x] Phase 3 — Ingredient knowledge and conflict rules
- [x] Phase 4 — Frontend foundation and core tracking
- [x] Phase 5 — Products
- [x] Phase 6 — Trigger detection engine and benchmark
- [x] Phase 7 — Skin weather
- [x] Phase 8 — AI chat
- [x] Phase 9 — Polish and portfolio readiness

Nothing is blocked.

## What works
- Sign up, log in, onboarding, settings.
- Daily check-in with face map, routine ticking, conflict warnings, streaks with freezes.
- Shelf: search, label scan (sample text until an AI key is set), typed entry, patch test, expiry,
  allergy flags.
- Case Files: trigger detection with confidence, evidence timeline and feedback.
- Skin weather for a chosen city.
- Chat (demo replies until an AI key is set) with an urgent-symptom safety check.

## How to run
Full steps in `README.md`. On this machine the backend `.venv`, `.env`, database and
`node_modules` are already set up:

```powershell
cd d:\Projects\skincare_new\backend;  .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload
cd d:\Projects\skincare_new\frontend; npm run dev
```

**Demo login:** `demo@punica.app` / `punica-demo`. Its history ends on the day it was seeded; run
`python -m scripts.seed_demo_user` from `backend` to bring it up to date.

## Verified
- `pytest`: 132 passed. `npm run build` passes.
- A fresh clone installs, migrates, seeds, passes the tests, serves a demo login and builds.
- Headless Edge: all pages at 375, 768 and 1280 px with no horizontal overflow, unnamed controls or
  console errors; core, shelf, insights, weather and chat flows.
- Live: Open-Meteo (city search, forecast, air quality) and Open Beauty Facts search.
- The benchmark reproduces `docs/BENCHMARK.md` exactly on a second run.

## Not verified
- Anthropic and Gemini providers against the real services (no key). Tested with fakes only.
- Label scanning of a real photo.
- Real phones, Safari, Firefox and screen readers.

## Known issues
- Trigger recall is modest (0.24 on simulated users); see `docs/BENCHMARK.md`.
- A dismissed finding cannot be restored from the app.
- Time zone is set at onboarding and has no setting.
- No password reset, account deletion or rate limiting: local use only.
- Open Beauty Facts entries are community data, often not in English, sometimes without ingredients.

## Next steps
1. Add an AI key (`AI_PROVIDER` in `backend/.env`) and try chat and label scan for real.
2. Add screenshots to the README.
3. Before publishing the repository, decide whether `GLOWGUIDE_AUDIT.md` and
   `backend/legacy_reference/` should be part of it.
4. Collect a few weeks of real logs and sanity-check the findings by hand.
5. Deployment (Postgres, HTTPS, rate limiting).
