# Progress

## Phases
- [x] Phase 0 — Secure the project
- [x] Phase 1 — Migrate and rename
- [x] Phase 2 — Backend foundation
- [x] Phase 3 — Ingredient knowledge and conflict rules
- [x] Phase 4 — Frontend foundation and core tracking
- [x] Phase 5 — Products
- [ ] Phase 6 — Trigger detection engine and benchmark
- [ ] Phase 7 — Skin weather
- [ ] Phase 8 — AI chat
- [ ] Phase 9 — Polish and portfolio readiness

## Verified so far
- Backend: `pytest` passes (66 tests at Phase 5).
- Frontend: `npm run build` passes; signup → onboarding → dashboard → check-in flow checked in headless Edge at 1280px and 375px; shelf add (typed, label scan with mock), patch test, expiry, pause and allergy flags checked the same way.
- Not verified: live Open Beauty Facts search from the UI, and real AI providers (no key).

## Next steps
Phase 6: trigger engine in `backend/app/services/triggers/`, simulator, benchmark, demo user, `/insights` page.
