# Punica 🍎

**A skincare tracker that looks for *your* breakout triggers.** Log your routine and your days;
Punica searches your own history for the products, ingredients and habits that tend to come before
your flare-ups, and tells you how sure it is.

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

Code: [`backend/app/services/triggers/`](backend/app/services/triggers/).

### Benchmark

Measured on **300 simulated users** with known, planted triggers (not on real people). Full method,
ablations and limitations: [`docs/BENCHMARK.md`](docs/BENCHMARK.md).

| | Precision (top 3) | Recall (top 3) | Users with no trigger who were still shown one |
| --- | --- | --- | --- |
| **Punica** | **0.45** | 0.24 | **27%** |
| Punica, medium and high confidence only | 0.57 | 0.15 | 15% |
| Naive: highest raw flare rate | 0.16 | 0.33 | 100% |
| Naive: ingredient-conflict rules | 0.14 | 0.08 | 41% |
| Naive: most-used products | 0.11 | 0.22 | 100% |

- "High confidence" findings were right 70% of the time, "medium" 48%, "low" 33%.
- Recall is modest, and that is the honest result: two or three months of diary holds limited
  information. The naive ranking finds a few more triggers only by accusing everyone of something.
- With 30 days of data almost nothing is found. Usefulness starts around two to three months.

## Architecture

```mermaid
flowchart LR
  subgraph Browser
    UI[React 18 + Vite<br/>pages and components]
  end
  subgraph Server[FastAPI]
    API[Routes<br/>JWT auth, per-user data]
    TRIG[Trigger engine<br/>NumPy, SciPy, scikit-learn]
    RULES[Ingredient normaliser<br/>and conflict rules]
    CHAT[Chat context<br/>and safety rules]
    AI[AI provider<br/>mock / Gemini / Anthropic]
  end
  DB[(SQLite via SQLAlchemy<br/>Alembic migrations)]
  OBF[Open Beauty Facts]
  OM[Open-Meteo]

  UI -- JSON --> API
  API --> TRIG
  API --> RULES
  API --> CHAT --> AI
  API --> DB
  TRIG --> DB
  API -- products --> OBF
  API -- weather --> OM
  API -- reminders --> PUSH[Browser push services]
```

The engine itself is pure Python over plain data classes; only
[`store.py`](backend/app/services/triggers/store.py) touches the database, so the same code runs on
real logs and on simulated users.

## Tech stack

**Frontend:** React 18, Vite 5, React Router 6, Framer Motion, plain CSS with design tokens.
**Backend:** Python 3.13, FastAPI, SQLAlchemy 2, Alembic, Pydantic 2, Argon2 password hashing, JWT.
**Data:** NumPy, SciPy, scikit-learn, RapidFuzz.
**Reminders:** pywebpush, APScheduler, a service worker. **Tests:** pytest (external services mocked).

## Run it locally (Windows PowerShell)

You need Python 3.13 and Node 20 or newer.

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

**Demo login:** `demo@punica.app` / `punica-demo`. Its 60 days of history are made up, with two
patterns built in so there is something to see.

**Tests and benchmark** (from `backend\` with the virtual environment active):

```powershell
pytest
python -m scripts.run_benchmark    # about 5 minutes; rewrites docs/BENCHMARK.md
```

## Environment variables

Set in `backend/.env`. Everything works without any key.

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./punica.db` | Any SQLAlchemy URL |
| `JWT_SECRET` | temporary random value | Signs login tokens. Set it, or logins end on restart |
| `ACCESS_TOKEN_MINUTES` | `10080` (7 days) | Login lifetime |
| `AI_PROVIDER` | `mock` | `mock`, `gemini` or `anthropic` |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | empty | For `AI_PROVIDER=anthropic` |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | empty | For `AI_PROVIDER=gemini` |
| `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY` | empty | Push reminders; make them with the script above |
| `VAPID_SUBJECT` | empty | Contact for push services, `mailto:…`. Use a real one before going live |
| `SCHEDULER_ENABLED` | `true` | Whether this process sends the scheduled reminders |

The frontend reads `VITE_API_URL` (default `http://127.0.0.1:8000`).

With `mock`, chat replies and label scans are clearly marked samples.

Without VAPID keys, notifications only appear while Punica is open. Push also needs HTTPS anywhere
other than `localhost`, and on iPhone the app must be added to the home screen first.

## Screenshots

_To be added._

| Case Files | Shelf | Check-in | Dashboard |
| --- | --- | --- | --- |
| _screenshot_ | _screenshot_ | _screenshot_ | _screenshot_ |

## Limitations

- Findings are associations in one person's diary, not proof of cause.
- Detection has only been evaluated on simulated data written by the same author as the engine.
- Something used every single day cannot be assessed: there is nothing to compare it with.
- Effects slower than 3 days, ingredient interactions and dose are not modelled.
- The ingredient list covers about 140 common ingredients; unknown ones are tracked but have no class.
- The Gemini and Anthropic integrations are tested against fakes, not yet against the live services.
- Local use only: no rate limiting, password reset or email verification, and the login token is kept
  in the browser's local storage.
- The chat safety check is keyword based and will miss some phrasings.
- The shared catalog has no moderation yet: anyone signed up can add a product name others will see.
- Push reminders are sent by a job inside the API process, so they need it running.

## Medical disclaimer

Punica spots patterns in your own logs — it can't diagnose. For persistent, painful or sudden
reactions, please see a dermatologist. Swelling of the face or lips, or difficulty breathing, needs
urgent medical care.

## Roadmap

- A glow pet that grows with your streak
- Skin Wrapped: a yearly look back
- Skincare buddies
- Prescription tracking
- Deployment (Postgres, HTTPS, rate limiting, account recovery)

## Project notes

[Progress](docs/PROGRESS.md) · [Decisions](docs/DECISIONS.md) · [Benchmark](docs/BENCHMARK.md)

Weather data by [Open-Meteo](https://open-meteo.com/). Product data from
[Open Beauty Facts](https://world.openbeautyfacts.org/), under the Open Database License.
