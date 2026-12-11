# Progress

## Round 2
- [x] Onboarding: several skin types, custom concerns and dislikes, finale
- [x] Indian products: shared catalog, 166-name starter list, fuzzy search, barcode lookup
- [x] Expiry reminders: in-app bell, browser notifications, PWA, Web Push
- [x] Pomegranate design: logo, seed counting, new dashboard, liquid jars
- [x] Tests, build, page checks, docs

Round 1 (phases 0 to 9) was already complete. Nothing is blocked.

## ⚠️ Read this first: your local database was damaged and restored
Migration 0002 (skin types) deleted your logs, shelf, routine history and findings in
`backend/punica.db`: rebuilding the `users` table on SQLite cascaded to everything linked to it.
It was restored from a backup taken just before, with every row count matching, and migrations now
run safely (decision 50, with a test). Nothing had changed since the backup. If anything looks
missing, the backups are in `.tmp/` (`punica.before-round2.db` is the original).

Your database was then migrated to 0003 and 0004 (backed up first, no rows lost).

## Setup you may need
| What | Why | How |
| --- | --- | --- |
| **AI key** | Label scan returns demo sample text and chat gives demo replies without one | Set `AI_PROVIDER` and its key in `backend/.env`, restart |
| **VAPID keys** | Push reminders when the app is closed | Already generated into your local `backend/.env`. On a server, run `python -m scripts.generate_vapid_keys` |
| **`VAPID_SUBJECT`** | Push services want a contact | It is a placeholder (`mailto:admin@example.com`). Put a real address in before going live |
| **New packages** | pywebpush, APScheduler | Installed in `backend\.venv`. Elsewhere: `pip install -r requirements.txt`, `alembic upgrade head` |
| **HTTPS** | Push and install only work on `localhost` or HTTPS | Part of deployment |

To try reminders: Settings → "Remind me before products expire 🔔", then open a jar and set
"Opened on" so its date is within 30 days.

## How to run
Full steps in `README.md`.

```powershell
cd d:\Projects\skincare_new\backend;  .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload
cd d:\Projects\skincare_new\frontend; npm run dev
```

**Demo login:** `demo@punica.app` / `punica-demo`. Its history ends on the day it was seeded; run
`python -m scripts.seed_demo_user` from `backend` to bring it up to date.

## Verified
- `pytest`: 210 passed. `npm run build` passes. Models match the migrations.
- Headless Edge: every page at 375, 768 and 1280 px with no horizontal overflow, unnamed controls or
  console errors; onboarding, core, shelf, catalog, reminders, design, insights, weather and chat flows.
- Notifications actually shown by the browser, and a push subscription created with Edge's service.
- Reduced motion stops the jar liquid, floating seeds and logo animation.

## Not verified
- **A push actually arriving with the app closed.** The sending code is tested with only the network
  faked; no real push was sent.
- Anthropic and Gemini against the real services; scanning a real label photo.
- A real barcode that Open Beauty Facts knows (tested with a fake reply).
- Installing the PWA; real phones, Safari, Firefox and screen readers.
- **Starter product names.** Some were checked by web search, the rest are from general knowledge.
  Spot-check them against current listings. They contain no ingredients by design.

## Known issues
- The shared catalog is unmoderated and unlimited. Suggested corrections are stored in
  `product_suggestions` with no screen to review them. Needed before real users.
- Catalog search compares every product in Python: fine for thousands, not for hundreds of thousands.
- Removing and re-adding a product counts towards its popularity again.
- A reminder shows on whichever claims it first (this browser or push), not on every device.
- Camera barcode scanning is not built; the number is typed.
- Trigger recall is modest (0.24 on simulated users); see `docs/BENCHMARK.md`.
- A dismissed finding cannot be restored. Time zone has no setting.
- No password reset, account deletion or rate limiting: local use only.

## Next steps
1. Add an AI key and try label scan on a real Indian label; that is what fills the starter catalog.
2. Check one real push on your phone once deployed over HTTPS.
3. Spot-check the starter names.
4. Build moderation for the shared catalog before inviting anyone else.
5. Add screenshots to the README.
6. Before publishing the repository, decide whether `GLOWGUIDE_AUDIT.md` and
   `backend/legacy_reference/` should be part of it.
7. Deployment (Postgres, HTTPS, rate limiting).
