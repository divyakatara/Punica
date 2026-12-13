# Punica 🍎

**A skincare tracker that searches your own logs for your breakout triggers, and tells you how sure it is.**

**Live demo:** _link coming soon_<br>
**Demo login:** `demo@punica.app` / `punica-demo` (its history is made up, with two patterns built in)

| Case Files | Daily check-in | Shelf |
| :---: | :---: | :---: |
| ![Case Files: two suspects with their evidence and timelines](docs/screenshots/insights.png) | ![Check-in with breakouts marked on a face map](docs/screenshots/check-in.png) | ![Shelf of products drawn as jars with time left](docs/screenshots/shelf.png) |

It spots patterns. It does not diagnose, and it never claims that one thing caused another.

## Features

- **Case Files**: ranked suspects with the delay ("2 days after"), the evidence behind them, a day-by-day
  timeline, a confidence label, and "That's it / Not it" feedback. "Helpers" are listed separately.
- **Shelf**: add products by search, label photo, barcode number or typing. Ingredients are
  normalised, things your skin dislikes are flagged, expiry is tracked, and new products can start as a
  7-day patch test. Jars hold liquid that runs down as the product nears its date.
- **Shared catalog**: what users add becomes searchable for everyone (never who added it), marked as
  community data until verified, with suggested corrections. Fuzzy search as you type, plus a starter
  list of 166 products sold in India (names only; ingredients come from real labels).
- **Expiry reminders**: a bell in the app, browser notifications and Web Push at 30 days, 7 days and
  expiry, at most once each. Installable as a basic app (PWA).
- **Daily check-in**: skin, a tappable face map, stress, sleep, food, cycle and environment. Anything
  skipped is stored as "not logged", never as "no".
- **Routine**: morning and evening checklists with gentle warnings about ingredients that clash.
- **Skin weather**: UV, humidity and air quality for your city, with a tip or two.
- **Ask Punica**: a chat that answers from your own shelf, logs and patterns, with a rule-based
  safety check for urgent symptoms.
- Streaks with freezes, counted in pomegranate seeds. Onboarding accepts several skin types and your
  own concerns and dislikes. Animations respect your reduced-motion setting.

<details>
<summary><b>More screenshots</b>: landing, onboarding, dashboard, chat, mobile</summary>

| Landing | Onboarding finale |
| :---: | :---: |
| ![Landing page](docs/screenshots/landing.png) | ![Onboarding finale summarising the new profile](docs/screenshots/onboarding.png) |
| **Dashboard** | **Ask Punica** (demo mode, no AI key) |
| ![Dashboard with streak, check-in and routine](docs/screenshots/dashboard.png) | ![Chat answering from the logged patterns](docs/screenshots/chat.png) |

<img src="docs/screenshots/dashboard-mobile.png" alt="Dashboard on a 375 px wide phone screen" width="280">

</details>

## How trigger detection works

1. **Define a bad day for you.** A *flare day* is more breakouts than your recent normal, real
   irritation, or a skin score well below your usual.
2. **Line up what came before.** For every product, ingredient, ingredient type and habit, did it
   happen 1, 2 or 3 days earlier? Ingredients that only ever appear together are reported as one
   group, because no method can tell them apart.
3. **Compare, cautiously.** A Bayesian (Beta-Binomial) estimate of flare risk with and without each
   factor, with a prior that stops three lucky coincidences looking dramatic.
4. **Correct for fishing.** Hundreds of comparisons per person will turn up flukes. A finding must pass
   false-discovery control *and* a permutation test that replays the search with your flare days
   shifted in time.
5. **Adjust.** A regularised logistic regression weighs the candidates against stress, sleep and
   cycle phase.

Code: [`backend/app/services/triggers/`](backend/app/services/triggers/). The engine is pure Python
over plain data classes; only [`store.py`](backend/app/services/triggers/store.py) touches the
database, so the same code runs on real logs and on simulated users.

## Benchmark

**These are simulation results, not results on real people:** 300 simulated users with known, planted
triggers. Full method, ablations and limitations: [`docs/BENCHMARK.md`](docs/BENCHMARK.md).

| | Precision (top 3) | Recall (top 3) | Users with no trigger who were still shown one |
| --- | --- | --- | --- |
| **Punica** | **0.45** | 0.24 | **27%** |
| Punica, medium and high confidence only | 0.57 | 0.15 | 15% |
| Baseline: highest raw flare rate | 0.16 | 0.33 | 100% |
| Baseline: ingredient-conflict rules | 0.14 | 0.08 | 41% |
| Baseline: most-used products | 0.11 | 0.22 | 100% |

- Precision is 0.45 against 0.16 for the raw-flare-rate baseline. That still means **more than half of
  the suspects shown were wrong** in simulation, so treat a finding as something to test.
- "High confidence" findings were right 70% of the time, "medium" 48%, "low" 33%.
- Recall is modest: two or three months of diary holds limited information. The raw ranking finds a
  few more triggers only by accusing everyone of something.
- With 30 days of data almost nothing is found. Usefulness starts around two to three months.

## Architecture

```mermaid
flowchart LR
  subgraph Browser["Browser (Vercel)"]
    UI[React 18 + Vite<br/>pages, service worker]
  end
  subgraph Server["FastAPI (Render)"]
    API[Routes<br/>JWT auth, per-user data]
    TRIG[Trigger engine<br/>NumPy, SciPy, scikit-learn]
    RULES[Ingredient normaliser<br/>and conflict rules]
    CHAT[Chat context<br/>and safety rules]
    AI[AI provider<br/>mock / Gemini / Anthropic]
    JOB[Reminder job<br/>APScheduler]
  end
  DB[(PostgreSQL on Supabase<br/>SQLite locally)]
  OBF[Open Beauty Facts]
  OM[Open-Meteo]
  PUSH[Browser push services]

  UI -- JSON --> API
  API --> TRIG
  API --> RULES
  API --> CHAT --> AI
  API --> DB
  TRIG --> DB
  JOB --> DB
  JOB --> PUSH
  API -- products --> OBF
  API -- weather --> OM
```

## Tech stack

- **Frontend:** React 18, Vite 5, React Router 6, Framer Motion, plain CSS with design tokens.
- **Backend:** Python 3.13, FastAPI, SQLAlchemy 2, Alembic, Pydantic 2, Argon2 password hashing, JWT.
- **Data:** PostgreSQL (psycopg 3) or SQLite; NumPy, SciPy, scikit-learn, RapidFuzz.
- **Reminders:** pywebpush, APScheduler, a service worker.
- **Testing:** pytest, with external services faked; Playwright for the screenshots.
- **Hosting:** Vercel, Render and Supabase, all on free tiers.

## Local setup

Windows PowerShell. You need Python 3.13 and Node 20 or newer.

```powershell
# 1. Backend
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env        # then set JWT_SECRET (see the comment in the file)
alembic upgrade head
python -m scripts.seed_demo_user   # optional demo account
python -m scripts.generate_vapid_keys  # optional, for push reminders
uvicorn app.main:app --reload      # http://127.0.0.1:8000 (API docs at /docs)

# 2. Frontend, in a second terminal
cd frontend
npm install
npm run dev                        # http://localhost:5173
```

**Tests and benchmark** (from `backend\` with the virtual environment active):

```powershell
pytest
python -m scripts.run_benchmark    # about 5 minutes; rewrites docs/BENCHMARK.md
```

**Deploying:** [`docs/DEPLOY.md`](docs/DEPLOY.md) has click-by-click steps.

### Environment variables

Set in `backend/.env`. Local use works without any key.

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./punica.db` | SQLite, or a `postgresql://` URL |
| `JWT_SECRET` | temporary random value | Signs login tokens. Set it, or logins end on restart |
| `ACCESS_TOKEN_MINUTES` | `10080` (7 days) | Login lifetime |
| `ALLOWED_ORIGINS` | the local dev addresses | Web addresses allowed to call the API, comma-separated |
| `AI_PROVIDER` | `mock` | `mock`, `gemini` or `anthropic` |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | empty | For `AI_PROVIDER=anthropic` |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | empty | For `AI_PROVIDER=gemini` |
| `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY` | empty | Push reminders; make them with the script above |
| `VAPID_SUBJECT` | empty | Contact for push services, `mailto:…`. Use a real one before going live |
| `SCHEDULER_ENABLED` | `true` | Whether this process sends the scheduled reminders |

The frontend reads `VITE_API_URL` (default `http://127.0.0.1:8000`).

With `mock`, chat replies and label scans are clearly marked samples. Without VAPID keys,
notifications only appear while Punica is open. Push also needs HTTPS anywhere other than
`localhost`, and on iPhone the app must be added to the home screen first.

## Limitations

- Findings are associations in one person's diary, not proof of cause.
- Detection has only been evaluated on simulated data written by the same author as the engine.
- Something used every single day cannot be assessed: there is nothing to compare it with.
- Effects slower than 3 days, ingredient interactions and dose are not modelled.
- The ingredient list covers about 140 common ingredients; unknown ones are tracked but have no class.
- The Gemini and Anthropic integrations are tested against fakes, not yet against the live services.
- Not ready for real users: no rate limiting, password reset, email verification or account deletion,
  and the login token is kept in the browser's local storage.
- The demo account is shared, so anyone can change what is in it.
- The shared catalog has no moderation yet: anyone signed up can add a product name others will see.
- The chat safety check is keyword based and will miss some phrasings.
- Free hosting sleeps when idle, so the first request can take about a minute, and scheduled push
  reminders are not dependable there.

## Medical disclaimer

Punica spots patterns in your own logs — it can't diagnose. For persistent, painful or sudden
reactions, please see a dermatologist. Swelling of the face or lips, or difficulty breathing, needs
urgent medical care.

---

[Progress](docs/PROGRESS.md) · [Decisions](docs/DECISIONS.md) · [Benchmark](docs/BENCHMARK.md) ·
[Deploy](docs/DEPLOY.md)

Weather data by [Open-Meteo](https://open-meteo.com/). Product data from
[Open Beauty Facts](https://world.openbeautyfacts.org/), under the Open Database License.
