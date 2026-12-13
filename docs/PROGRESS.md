# Progress

## Portfolio and deployment prep (13 December 2026)
- [x] Repo hygiene: ignore rules checked; git history scanned, no secrets ever committed
- [x] Deployment files: `render.yaml`, `frontend/vercel.json`, Postgres support, `ALLOWED_ORIGINS`,
      demo seed script, [`DEPLOY.md`](DEPLOY.md)
- [x] Screenshots and README
- [ ] **Deploy it** (needs your accounts): follow [`DEPLOY.md`](DEPLOY.md), then put the link in
      the README's "Live demo" line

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
- `pytest`: 213 passed and 1 skipped on SQLite; 214 passed on a local PostgreSQL 17.
- `npm run build` passes. Models match the migrations on both databases.
- Headless Edge against the app on PostgreSQL: core, shelf, catalog, reminders, insights, weather,
  chat, onboarding and design flows, and a sweep of page widths, with no console errors.
- The deployed-demo seed script against PostgreSQL (run twice; refuses SQLite and bad addresses).

## Not verified
- **The actual deployment.** Nothing has run on Render, Supabase or Vercel, and the click-by-click
  wording in `DEPLOY.md` may differ from what those sites show.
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
- No password reset, account deletion or rate limiting: not ready for real users.
- On Render's free plan the service sleeps, so scheduled push reminders are not dependable.
- The public demo account is shared: anyone can change its data. Re-seed it to reset.

## Next steps
1. Deploy with [`DEPLOY.md`](DEPLOY.md) and add the live link to the README.
2. Add an AI key and try label scan on a real Indian label; that is what fills the starter catalog.
3. Check one real push on your phone once deployed.
4. Spot-check the starter names.
5. Add rate limiting and catalog moderation before inviting anyone else.
