# GlowGuide — Technical Handover Audit

Audit date: 2026-12-11. Read-only: the only file added to the project folders is this one.

Evidence labels: **verified** = executed or observed during this audit. **by reading** = from source only. **inferred** = a conclusion from indirect evidence.

## 0. Which Folder Is the Real Project

Note: the audit started in `d:\Projects\skincare`, which is one of the folders recommended for deletion.

### Comparison

| | `skincare/` | `skincare app/` | `skincare_new/` |
|---|---|---|---|
| Contents | Backend only | Backend only, plus `.venv` | **Frontend** + stub backend + README |
| Stack | FastAPI, PyMongo (unused) | FastAPI, Motor/MongoDB | React 18 + Vite 5; FastAPI stub |
| Files (no deps/caches) | 13 | 26 (12 empty) | 22 (10 JSX, 5 CSS, 1 PY) |
| Git | Not a repo | Not a repo | Not a repo |
| Source dates | 2026-04-07 only | 04-07 to 04-16 | 04-16 to 05-16 (**newest**) |
| Frontend pages | None | None | Landing, Login, Signup, Onboarding, Dashboard |
| Endpoints | `/`, `/chatbot/next`, `/products/analyze`, `/routine/check` | `/`, `/logs` (GET, POST), `/routine` (GET, POST) | `/health` |
| Database code | Dead `database/db.py` | Real read/write code | None |
| Imports / starts (verified) | PASS / PASS | PASS / PASS | PASS / PASS; frontend build PASS |
| Role | First attempt | Second backend attempt | Fresh restart; current frontend |

### Lineage

- `skincare/` (created 04-07 17:46) is the first sketch. It has small services with working but flawed logic.
- `skincare app/` (created 04-07 20:03) rebuilt the backend. It copied the `routers/` and `services/` layout but left those files **empty**, grew the JSON data (4 → 20 ingredients, 15 compatibility rules), then added `routes/logs.py` and `routes/routine.py` with MongoDB.
- `skincare_new/` (created 04-16 17:19, restructured 05-16) is a restart. **No backend code was carried over.**

### A frontend appears to be missing

The `skincare app` backend was written for a frontend that is not in any of the three folders:
- CORS allows port 3000 (`main.py:11-14`).
- `models/daily_log.py:38-47` accepts camelCase `moods`, `skinSymptoms`, `foodNotes`.
- `models/routine.py` models routine steps with `completed` flags.

So a daily-log screen and a routine tracker probably existed (**inferred**). A content search of `d:\Projects\project-1`, `project-1 - Copy` and `ai & llm` found no match. `SkillGapAnalyser.zip`, the Recycle Bin, GitHub and editor local history were **not** searched. Check those if you remember having those screens.

### RECOMMENDED FOLDER TO KEEP: `d:\Projects\skincare_new`

1. It has the only frontend, and it builds.
2. It is the newest, and the only one named GlowGuide, with a README and a clean `frontend/` + `backend/` layout.
3. Everything of value elsewhere is a few small Python and JSON files that are easy to copy in. Moving the frontend the other way would be more work for a worse layout.

Its backend is **not** the best one. It is a health check only, so migrate from `skincare app`.

### UNIQUE CONTENT TO MIGRATE

`A` = `d:\Projects\skincare app\skincare-assistant\backend`, `B` = `d:\Projects\skincare\backend`. Destinations are relative to `skincare_new\`.

| Source | Destination | Why it matters |
|---|---|---|
| `A\data\ingredients.json` | `backend\data\ingredients.json` | 20 ingredients with skin-type suitability. Seed data. Not loaded by any code yet. |
| `A\data\rules.json` | `backend\data\compatibility_rules.json` | 15 pair rules (7 conflict, 2 timing, 6 safe) with severity and explanation. The most valuable content. Not loaded by any code yet. |
| `A\routes\logs.py` | `backend\routes\logs.py` | Daily-log save and list. |
| `A\routes\routine.py` | `backend\routes\routine.py` | Routine save and fetch. |
| `A\models\daily_log.py` | `backend\models\daily_log.py` | Log schema; matches the historical payload. |
| `A\models\routine.py` | `backend\models\routine.py` | AM/PM step schema. |
| `A\models\user.py` | `backend\models\user.py` | Skin type, concerns, allergies. Add `age` from `B\models\user.py`. |
| `A\db.py` | `backend\db.py` | Motor connection and collections. |
| `A\main.py` | merge into `backend\main.py` | CORS and router wiring. Keep `/health`; change the origin to `http://localhost:5173`. |
| `A\requirements.txt` | merge into `backend\requirements.txt` | Adds `motor`, `pymongo`, `python-dotenv`, `pydantic`. |
| `B\models\product.py` | `backend\models\product.py` | The only product model with an `ingredients` list. |
| `B\services\compatibility.py` | `backend\services\compatibility.py` | Conflict-check skeleton, and the AHA/BHA class idea. Rewrite it to use the JSON rules. |
| `B\routers\routine.py`, `B\routers\products.py` | reference for new endpoints | Ideas: `POST /routine/check`, `POST /products/analyze`. |
| `B\services\ingredient_checker.py` | optional reference | Good/bad/neutral labelling; the newer JSON supersedes it. |
| `B\data\rules.json` | `backend\data\routine_advice.json` | Different from A's rules: advice text per `skinType:concern`. |
| `B\data\ingredients.json` | `backend\data\ingredient_warnings.json` | Only source of per-ingredient `warnings` text (4 ingredients). |
| `B\services\rule_engine.py` | optional reference | Three-question chat flow (skin type → acne → stress). |

Do not copy: `.venv`, `__pycache__`, `node_modules`, `.env`, `uvicorn-smoke.*`, A's empty `routers/` and `services/` files, `A\database\connection.py` (unused duplicate of `db.py`; its `lifestyle` and `products` collection names are the only difference).

### SAFE TO DELETE

After the migrations above, **`skincare/` and `skincare app/` hold nothing else of value that I found**. Things to confirm first:
- The missing frontend question above.
- `.venv` is disposable. It cannot be moved; recreate it in `skincare_new\backend`.
- MongoDB data is stored by the MongoDB service, not in these folders, so deleting them does not delete it. I did not open any database.
- The editor workspace is rooted at `d:\Projects\skincare`; reopen it at `skincare_new` after deleting.

### SECRETS WARNING

| File | Variable names | Note |
|---|---|---|
| `skincare app\skincare-assistant\backend\.env` | `MONGO_URL`, `DB_NAME` | `MONGO_URL` points at localhost with no embedded credentials. `DB_NAME` **differs from the code default** (`skincare_app`). Save it, or old data will seem to be missing. |

No `.env` or credential file in `skincare/`. No API keys or passwords hardcoded in any folder. `skincare\backend\database\db.py:20` hardcodes a local connection string without credentials.

---

## 1. Executive Summary

- The kept project is a **small UI prototype**: five screens, mock auth, in-memory state, no API calls.
- Frontend and backend have **never been connected** in any surviving code. There is no `fetch` or `axios` anywhere.
- None of the core goals works end to end: no routine tracking, product tracking, daily check-in screen, conflict detection in the app, AI, or medical disclaimer.
- The visual foundation is good and close to the brief.
- Two serious UI bugs: double-clicking Continue in onboarding can blank the app, and phones have no Log out button.
- There is no version control, no tests and no lint anywhere.

## 2. Exact Technology Stack and Versions

### Frontend (`skincare_new/frontend`, installed = lockfile)

| Item | Declared | Installed | Latest at audit |
|---|---|---|---|
| react, react-dom | ^18.2.0 | 18.3.1 | 19.3.1 |
| react-router-dom | ^6.22.0 | 6.30.3 | 7.18.7 (6.30.6 available in 6.x) |
| vite | ^5.4.8 | 5.4.21 | 8.4.2 |
| @vitejs/plugin-react | ^4.3.1 | 4.7.0 | 6.3.1 |

JavaScript/JSX (no TypeScript). Plain global CSS with custom properties. No UI library, icon library, animation library, state library, linter or test runner. Node 24.11.1, npm 11.6.2 on this machine.

`npm outdated` ran (verified). Vite warns that its CJS Node API is deprecated, because `package.json` has no `"type": "module"`. One extraneous package: `undici-types`.

### Backend

| Package | `skincare_new` req. | `skincare app` req. (pins) | In `skincare app\.venv` | System Python 3.13 |
|---|---|---|---|---|
| fastapi | unpinned | 0.111.0 | 0.135.3 | 0.128.0 |
| uvicorn | `uvicorn[standard]` | 0.29.0 | 0.44.0 | 0.38.0 |
| pydantic | — | 2.7.1 | 2.13.1 | 2.12.5 |
| motor | — | 3.4.0 | 3.7.1 | 3.7.1 |
| pymongo | — | 4.7.2 | 4.16.0 | 4.18.1 |
| python-dotenv | — | 1.0.1 | 1.2.2 | 1.2.1 |

- Python: `.venv` is 3.13.1. The machine also has 3.11 and 3.14 (the `py` default), which lack FastAPI.
- The installed versions do not match the pins; the pinned set was not tested.
- `motor` is deprecated by MongoDB in favour of PyMongo's async API.
- `skincare/backend` pins: fastapi 0.115.12, uvicorn 0.34.1, pydantic 2.11.3, pymongo 4.12.0.

### Commands

```powershell
# Frontend, from skincare_new\frontend
npm install
npm run dev        # Vite, default http://localhost:5173
npm run build
npm run preview

# Backend, from skincare_new\backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload   # default http://127.0.0.1:8000
```

The README says `python -m venv`; use an explicit version to avoid picking an unintended interpreter.

## 3. Folder Tree and Git History

**Git: none of the three folders, nor `d:\Projects`, is a git repository.** No branches, commits or history. Dates in this report come from the filesystem.

```text
skincare_new/
├── README.md
├── backend/
│   ├── main.py                  (GET /health only)
│   ├── requirements.txt
│   ├── models/  routes/  services/        (all empty)
└── frontend/
    ├── index.html
    ├── package.json, package-lock.json, vite.config.js
    ├── public/                  (empty)
    └── src/
        ├── main.jsx, App.jsx
        ├── components/  AppNavbar.jsx, AppFooter.jsx
        ├── context/     AppContext.jsx
        ├── pages/       Landing, Login, Signup, Onboarding (.jsx), Dashboard.jsx, Onboarding.css
        ├── styles/      global, marketing, auth, dashboard (.css)
        ├── hooks/  utils/       (empty)

skincare/backend/
├── main.py, requirements.txt
├── data/        ingredients.json, rules.json
├── database/    db.py
├── models/      product.py, user.py
├── routers/     chatbot.py, products.py, routine.py
└── services/    compatibility.py, ingredient_checker.py, rule_engine.py

skincare app/skincare-assistant/backend/
├── .env, main.py, db.py, requirements.txt
├── uvicorn-smoke.err, uvicorn-smoke.out
├── data/        ingredients.json, rules.json
├── database/    __init__.py (empty), connection.py
├── models/      daily_log.py, routine.py, user.py, user_profile.py (empty)
├── routes/      logs.py, routine.py          ← live
├── routers/     chatbot.py, products.py, routine.py   ← all empty
└── services/    compatibility.py, ingredient_checker.py, rule_engine.py   ← all empty
```

Structural flags: `routes/` vs `routers/` and `db.py` vs `database/connection.py` duplicates in `skincare app`; empty placeholder folders in `skincare_new` (git will not track them). `uvicorn-smoke.err` records a successful start on port 8001.

## 4. Frontend Architecture

- Entry: `index.html` → `src/main.jsx` (StrictMode, `BrowserRouter`, imports `global.css`) → `src/App.jsx`.
- `App.jsx` wraps routes in `AppProvider` and defines three guards: `RequireAuth` (**unused**, lines 10-13), `RequireOnboarding`, `DashboardRoute`.
- One Context (`context/AppContext.jsx`) holds all shared state. No services layer, API client or custom hooks apart from `useApp`.
- CSS is global and imported per component. `.primary-button` and `.eyebrow` live in `marketing.css`, and the auth and dashboard pages get them only because `AppNavbar` imports that file.

## 5. All Routes and Pages

| Page | File (`src/…`) | URL | What it does | Data | Status |
|---|---|---|---|---|---|
| Landing | `pages/Landing.jsx` | `/` | Hero, phone mock, 3 feature cards, CTAs. Links work. | Hardcoded (`78%`, "insight") | **UI ONLY** |
| Login | `pages/Login.jsx` | `/login` | Validates format; any email + 6-char password logs in after 650 ms. | Mock | **UI ONLY** |
| Signup | `pages/Signup.jsx` | `/signup` | Validates; creates in-memory user → onboarding. | Mock | **UI ONLY** |
| Onboarding | `pages/Onboarding.jsx` | `/onboarding` | 4 steps: name, skin type, concerns, daily time. | User input, memory only | **PARTIAL** (crash bug, not saved) |
| Dashboard | `pages/Dashboard.jsx` | `/dashboard` | Greeting; streak card (always 0), skin profile, "Routine tracker" placeholder. No buttons besides navbar. | Session memory + hardcoded | **UI ONLY** |
| Fallback | `App.jsx:46` | `*` | Redirects to `/`. | — | Works |

No routes exist for routine tracker, products, daily log or chat.

Verified in headless Edge against the production build:
- Logged out, `/onboarding` and `/dashboard` redirect to `/login`.
- Signup → onboarding → dashboard works and shows the chosen skin type and concern.
- Login with a never-registered account reaches the dashboard.
- Refreshing `/dashboard` returns to `/login`.

## 6. Major Components

| Component | Path (`src/…`) | Notes |
|---|---|---|
| `AppNavbar` | `components/AppNavbar.jsx` | Brand, Home/Dashboard links, auth actions, logout. |
| `AppFooter` | `components/AppFooter.jsx` | Landing only. |
| `AppProvider` / `useApp` | `context/AppContext.jsx` | All shared state. |
| Route guards | `App.jsx:10-28` | Client-side only. |

There are no reusable Button, Card, Input or Chip components; styling is reused by class name. The password field markup is duplicated between Login and Signup.

## 7. Feature Implementation Status

| Feature | Status in `skincare_new` | Elsewhere |
|---|---|---|
| AM/PM routine tracking | PLANNED (dashboard text) | Backend only in `skincare app` (**PARTIAL**: no dates, no UI) |
| Streaks | UI ONLY (`streak` is always 0) | — |
| Product tracking / search / manual add | Missing | Product model in `skincare` |
| Daily skin check-in and lifestyle log | PLANNED (landing text) | Backend only in `skincare app` (**PARTIAL**) |
| Ingredient conflict detection | PLANNED (landing text) | `skincare`: 3 hardcoded pairs, **BROKEN** for real names; `skincare app`: 15 rules as data, no code |
| Recommendations | Missing | Advice strings in `skincare/data/rules.json`, not served |
| AI chat | PLANNED | `skincare`: fixed 3-question script, no AI |
| "Not a doctor" disclaimer | **Missing everywhere** | — |
| Onboarding questionnaire | PARTIAL | — |
| Auth | UI ONLY (mock) | — |

## 8. State Management and Data Flow

| Data | Source | Held in | Survives refresh |
|---|---|---|---|
| `user` {email, name} | Login/Signup forms | Context | No |
| `isOnboarded` | `login()` forces `true`; `signup()` `false` | Context | No |
| `profile` {name, skinType, concerns[], routineTime} | Onboarding | Context | No |
| `logs` [] | Never written or read | Context (dead) | No |
| `streak` 0 | Never updated | Context | No |
| Form and step state | Pages | `useState` | No |

- Passwords are validated for length and then discarded.
- No `useEffect`, localStorage, sessionStorage or network calls (verified: both storages empty after a full flow).
- `setProfile`, `logs`, `setLogs`, `setStreak` are exposed but unused.
- `routineTime` is collected and never displayed.
- **The frontend is not connected to any backend.**

## 9. Data Models, Database and Fitness for Trigger Detection

### Actual shapes (all from the other two folders unless stated)

```text
User        { id?, skin_type, concerns[], allergies[] }          # skincare app; no endpoint uses it
UserProfile { user_id, age?, skin_type, concerns[] }             # skincare; unused
Product     { name, category, ingredients[] }                    # skincare; unused
RoutineStep { id, name, product: string, completed }             # skincare app ("Product" class)
Routine     { morning: RoutineStep[], night: RoutineStep[],
              completion_status: {morning, night} }
DailyLog    { date, mood[], symptoms[], digestion[],
              food: {breakfast[], lunch[], dinner[], snacks[]},
              food_notes: {breakfast, lunch, dinner, snacks},
              habits: {sleep: str, water: str, exercise: bool, alcohol: bool} }
Frontend    { user: {email, name}, profile: {name, skinType, concerns[], routineTime} }
```

### Database

- MongoDB via Motor (`skincare app/.../db.py`). Collections: `users` (never used), `logs`, `routines`. No schema validation, indexes, migrations or seed scripts.
- A local MongoDB Windows service is running and listening on `127.0.0.1:27017` (verified).
- **No database operation was issued during this audit**, so end-to-end reads and writes are unverified.
- `skincare_new` has no database code or driver listed.

### Fitness for trigger detection: **not fit**

| Requirement | Today |
|---|---|
| Time-stamped logs | Partial: `date` stored as ISO string. No timestamp; defaults to server date; duplicates per day allowed. |
| Logs belong to a user | **No** `user_id` anywhere. |
| Products linked to logs | **No.** |
| Ingredients stored per product | **No** in the live backend; `routine.product` is free text. |
| Reconstruct a past day's routine | **No.** One document `_id="default"` is overwritten (`routes/routine.py:8,19-23`); completion has no date. |
| Breakout severity and location | **No**; only free-form `symptoms[]`. |
| Usable lifestyle values | `sleep` and `water` are strings. No stress, menstrual cycle or environment fields. |
| Distinguish "no" from "not logged" | **No**; booleans default to `false`, lists to empty. |

Suggested target (recommendation): `users`; `ingredients` (canonical INCI name + aliases + class such as AHA/BHA/retinoid); `products` with ordered ingredient links; `user_products` (start and stop dates); `routine_events` (user, local date, AM/PM, product, timestamp); `daily_logs` unique per user and date with typed, nullable values; `breakouts` (date, face zone, severity).

## 10. Backend API Endpoints

| Folder | Method and path | Request | Response | Notes |
|---|---|---|---|---|
| `skincare_new` | GET `/health` | — | `{status}` | Verified 200. The only endpoint in the kept project. |
| `skincare app` | GET `/` | — | message | Verified 200. |
| `skincare app` | POST `/logs` | untyped `dict` | `{message}` or `{error}` | Invalid input → **500** (verified). DB errors → 200 with error text. |
| `skincare app` | GET `/logs` | — | last 100 logs | No filter, paging or error handling. DB path not tested. |
| `skincare app` | GET `/routine` | — | routine | DB path not tested. |
| `skincare app` | POST `/routine` | `Routine` | saved routine | Invalid input → 422 (verified). |
| `skincare` | GET `/` | — | message | Verified 200. |
| `skincare` | POST `/chatbot/next` | `{current, answer}` | next question | `answer` ignored. |
| `skincare` | POST `/products/analyze` | `{ingredients[]}` | per-ingredient status | Case-sensitive (verified). |
| `skincare` | POST `/routine/check` | `[{ingredients[]}]` | `{issues[]}` | Misses `retinol` + `glycolic acid` (verified). |

Auth middleware: none anywhere. No response models on live routes. Services layer: only in `skincare`. CORS: only `skincare app`.

## 11. Authentication

**Classification: mock.**

- `AppContext.jsx:12-21`: `login`/`signup` just set an object in state. Any credentials succeed.
- No password hashing, tokens, sessions, user records or backend auth endpoints.
- Route protection is client-side only. Logged-in users can still open `/login` and `/signup`.
- No persistence: refresh logs the user out.
- Logout clears state, but the button is hidden below 520 px.
- `login()` sets `isOnboarded = true`, so a "returning" user with no profile can never reach onboarding (verified: dashboard shows "Ready after onboarding").
- `Signup.jsx:61` shows "Mock auth for now" to users.

## 12. External APIs and Services

| Service | Used by | State |
|---|---|---|
| Google Fonts (DM Serif Display, DM Sans) | `src/styles/global.css:6` | Real; no credentials |
| MongoDB (local) | `skincare app` `db.py`; `skincare` `database/db.py` (never imported) | Configured; not exercised |
| AI provider, Open Beauty Facts, vision, weather/UV/air, quotes, image storage | — | **None** |

## 13. Environment Variable Names

| Name | Where | Default in code |
|---|---|---|
| `MONGO_URL` | `skincare app`: `.env`, `db.py:8`, `database/connection.py:7` | local MongoDB |
| `DB_NAME` | same files | `skincare_app` |

No `.env.example` anywhere. The frontend references no `import.meta.env` variables.

## 14. Design System (with hex values)

Defined in `src/styles/global.css:8-36`. The theme is labelled "Hibiscus Bloom".

| Token | Hex | Token | Hex |
|---|---|---|---|
| `--hibiscus` | `#E8436A` | `--cream` | `#FDF8F5` |
| `--hibiscus-light` | `#F7899E` | `--petal` | `#FFF0F3` |
| `--hibiscus-pale` | `#FDE8ED` | `--bark` | `#3D2B2B` |
| `--hibiscus-deep` | `#B5254A` | `--bark-mid` | `#7A5555` |
| `--leaf` (green) | `#5E8A5E` | `--bark-light` | `#C4A4A4` |
| `--gold` | `#D4A853` | | |

Hardcoded outside tokens: `#fff`/`white` (many), `#fff8f9` (`auth.css:97`), `#2f2424` (`marketing.css:153`), repeated `rgba()` forms of the pink and green.

- Radii: 8 / 14 / 24 px (phone mock 34 px). Shadows: `--shadow-soft` (pink), `--shadow-card` (brown).
- Type: DM Serif Display headings, DM Sans body.
- Buttons: `.primary-button`, `.secondary-button`, `.ghost-button`; onboarding has its own `.ob-cta`, `.ob-back` (duplicate button system).
- Cards: `.feature-card`, `.routine-card`, `.insight-card`, `.dashboard-card`, `.auth-card`, `.ob-card` (the same border/shadow recipe repeated in three files).
- Breakpoints: 480, 520, 820, 840, 880 px — no shared scale.
- Icons and assets: emoji and a CSS "G" mark. No images, icon set or favicon.
- Animation: CSS only (`slideUp`, `float`, hover lifts, progress transition). **No Framer Motion** or similar. No `prefers-reduced-motion` handling.

**Fit with the brief:** good. Cream, rounded cards, soft shadows and elegant serif are all there. Differences: the pink is a saturated hibiscus/crimson more than pastel; green is a muted accent used sparingly; the playful, Gen Z, interactive side appears mostly in onboarding.

**Font weight issue:** only DM Sans 300–600 is loaded but 700 and 800 are used; DM Serif Display ships weight 400 only, while headings default to bold. The browser synthesises bold.

## 15. Build, Lint, Test and Import Results

| Check | Result | Detail |
|---|---|---|
| `node_modules` present (`skincare_new/frontend`) | PASS | Matches lockfile |
| Vite production build (output outside repo) | **PASS** | 46 modules; JS 180.88 kB (58.01 kB gzip), CSS 13.65 kB; CJS deprecation warning |
| Frontend lint | NOT RUN | Not configured |
| Frontend tests | NOT RUN | None exist |
| Browser flow check on the build | Ran | See sections 5 and 16 |
| `npm run dev` | NOT RUN | Avoided writing Vite's cache into the repo |
| `import main` — `skincare_new/backend` | **PASS** | Server started; `/health` 200 |
| `import main` — `skincare app` backend | **PASS** | Server started; `/` 200 |
| `import main` — `skincare/backend` | **PASS** | Server started; `/` 200 |
| Backend tests | NOT RUN | None exist |
| Database read/write | NOT RUN | Audit rule: do not touch databases |
| `npm audit` / `pip-audit` | NOT RUN | |

`skincare_new` has no `.venv` of its own; backend checks used the `skincare app` `.venv`, and imports also passed with system Python 3.13.

## 16. TODOs, Dead Code, Bugs and Security Concerns

No `TODO`, `FIXME` or `HACK` comments exist. Paths are in `skincare_new/frontend/src` unless stated.

### Bugs — kept project

| Severity | Location | Problem |
|---|---|---|
| **High** | `pages/Onboarding.jsx:99-115` | Continue stays enabled during the 300 ms transition, so two clicks advance twice. On step 3 this goes past the last step: `TypeError: Cannot read properties of undefined (reading 'question')` and a **blank app** (verified). On other steps it can skip a question (by reading). |
| **High** | `styles/marketing.css:333-335` + `components/AppNavbar.jsx:29` | `.ghost-button { display:none }` below 520 px hides **Log out** and the navbar Log in (Log out verified at 375 px). |
| Medium | `styles/marketing.css:298-300` | Nav links hidden below 820 px with no mobile menu; no Dashboard link (verified). |
| Medium | `context/AppContext.jsx:5-10` | All state lost on refresh (verified). |
| Medium | `context/AppContext.jsx:14` | Login marks any account as onboarded. |
| Medium | `pages/Onboarding.jsx:110,117-124` | Going Back to step 1 shows an empty name field (verified). |
| Low | `pages/Onboarding.jsx:103-105`, `App.jsx:19` | Completing onboarding flips the guard immediately, which likely cuts the exit animation and adds a second `/dashboard` history entry (by reading). |
| Low | `pages/Login.jsx:36-39`, `pages/Signup.jsx:38-41` | Timer not cleared; leaving the page within it still logs in and redirects (by reading). |
| Low | `pages/Dashboard.jsx:30-31` | Shows raw values (`oily`, `pores`) instead of labels. |
| Low | Signup and `Onboarding.jsx:7-14` | Name is asked twice. |
| Low | `index.html:6`, `package.json:2` | Still named "Skincare Assistant"; no favicon. |
| Content | `pages/Landing.jsx:33,44,57` | Invented "78%" and personal "insight"; "AI-powered" with no AI. No medical disclaimer. |

### Dead code and leftovers

- `App.jsx:10-13` `RequireAuth` unused.
- `AppContext.jsx:46-51` unused values.
- `pages/Signup.jsx:45` class `auth-page--signup` has no CSS.
- Empty folders: `backend/{models,routes,services}`, `frontend/public`, `src/{hooks,utils}`.

### Bugs — code to be migrated (`skincare app`)

- `routes/logs.py:16`: model construction is outside `try`, so bad input is a 500.
- `routes/logs.py:20-21`: exceptions returned as HTTP 200 with the raw error text (also an information leak).
- `routes/logs.py:15`: `payload: dict` bypasses FastAPI validation and docs.
- `main.py:11-14`: only port 3000 allowed; preflight from Vite's 5173 gets **400** (verified).
- `skincare/backend/services/compatibility.py:1-17`: case-sensitive exact match, and `AHA`/`BHA` never match real ingredient names.

### Status of the historical errors

| Error | Now |
|---|---|
| Missing `bson` | Does not occur in `.venv` (`bson` ships with `pymongo`). Don't `pip install bson`. |
| Wrong collection imports | Resolved: both routes import names that exist in `db.py`. |
| Uvicorn app import failure | Does not occur when run **from the backend folder**. Imports are folder-relative, so running from elsewhere would still fail. |
| 500 on POST `/logs` | **Still reproducible** with invalid input, e.g. `food.breakfast` as a string or a bad date. Valid input was not tested against the DB. |

### Security and privacy

- No authentication on any API. In `skincare app`, anyone who can reach it can read all health logs and overwrite the routine.
- All data would be shared between users (no ownership).
- Health data (digestion, mood, planned cycle tracking) needs access control, export/delete and consent before any public release or third-party AI call.
- No `.gitignore` anywhere: add one **before** `git init`.

## 17. Current Limitations

- Nothing persists.
- No frontend–backend connection.
- No screens for routine, products, daily log or chat.
- No user accounts or per-user data.
- Product and ingredient model is not usable for analysis.
- No version control, tests, lint, CI, `.env.example` or deployment setup.
- Mobile navigation is incomplete.

## 18. Readiness for Planned Features

| Feature | Reusable now | Missing | Where it plugs in |
|---|---|---|---|
| 1. Trigger-detection engine | `DailyLog` fields; ingredient JSON | User ownership, dated routine events, product→ingredient links, breakout records, weeks of data, the engine, minimum-data and confidence rules | `backend/services/triggers.py` + `routes/insights.py`. **Not ready**; data model first. |
| 2. Open Beauty Facts + label photo | `Product` model shape | Search proxy, ingredient parsing and normalisation, image upload, vision provider and key, manual correction UI | `backend/services/products.py`, `routes/products.py`, `pages/Products.jsx` |
| 3. AI chat on own logs | Nothing (the scripted flow is not a base) | LLM integration, retrieval of the user's logs, server-side key, disclaimer, safety limits | `backend/services/chat.py`, `routes/chat.py`, `pages/Chat.jsx` |
| 4. Streaks + freezes, quote of day | `streak` state and dashboard card | Dated completion events, server-side calculation, timezone handling, freeze ledger, quote source | `services/streaks.py`; `Dashboard.jsx:22-26` |
| 5. Tap-the-face map | Theme and card styles | Face SVG with zones, `breakouts` model | New component in the daily check-in page |
| 6. Case files | Card styles | Depends on 1; suspect records with confirmed/dismissed state | `pages/CaseFiles.jsx`, `routes/insights.py` |
| 7. Skin weather | Dashboard grid | Location consent, UV/humidity/AQI API, advice rules, daily snapshot stored with the log (useful for 1) | `services/weather.py`; dashboard card |
| 8. Later ideas | `routineTime`, onboarding animation patterns | Each needs persistence and accounts first; Shelfie needs `user_products` with opened/expiry dates; Wrapped and buddies need history and social features; prescriptions need secure file storage | After the data model |

Playful interactions will need an animation library; none is installed.

## 19. GAPS (against the historical handover)

| Handover item | Finding |
|---|---|
| React + Vite, JSX | **Exists.** |
| CSS approach | Plain CSS with custom properties. |
| FastAPI backend | **Partial**: split across three folders; kept one is a stub. |
| MongoDB | **Partial**: code only in `skincare app`; real writes unverified. |
| Mock auth | **Exists** (frontend only). |
| Landing, Login, Signup, Dashboard | **Exist** (UI only). |
| Onboarding "Step 2/4: skin type" with 5 options | **Exists** exactly (verified; shown as "2 / 4"). |
| Routine tracker page | **Not found**; backend only. Possibly lost frontend (section 0). |
| Product management page | **Never found.** |
| Daily logging page | **Not found**; backend only. Possibly lost frontend. |
| AI chatbot | **Never built** (scripted questions only). |
| Signup → Onboarding → Dashboard; Login → Dashboard | **Works**, mock. |
| Daily-log payload | **Exists** in `daily_log.py`, plus `date` and `food_notes`. |
| Past backend errors | See section 16. |
| **Cannot verify** | Whether a port-3000 frontend existed or where it went; what data the local MongoDB holds; whether valid writes succeed. |

---

**CURRENT PROJECT STATUS:** UI-only frontend prototype with mock auth and no persistence; usable backend fragments sit unconnected in an older folder.

## KEEP / REFACTOR / REPLACE

| Area | Verdict | Why |
|---|---|---|
| Frontend | **KEEP, then refactor** | Small, clean, builds, good visual base. Fix the two high bugs, add shared UI components and an API layer. |
| Backend | **KEEP the layout, REFACTOR the migrated routes** | `skincare app` routes are a reasonable reference but lack users, validation and error handling. Little code to protect. |
| Database | **REPLACE the schema** | It cannot support trigger detection. With so little built, the engine can still change cheaply: I would use PostgreSQL, since the analysis joins days, products and ingredients. MongoDB can work if you prefer it, with the same model. |
| Auth | **REPLACE** | Mock only. Use a managed provider, or FastAPI with Argon2 hashing and secure tokens. |

## Recommended Next 5 Tasks

1. **Secure the project.** Check for the missing frontend, add `.gitignore`, `git init` and commit `skincare_new` as it is, then migrate the files in section 0, save `DB_NAME`, commit, and only then delete the other folders.
2. **Design the data model** for users, products, ingredients, dated routine events, daily logs and breakouts (section 9). Choose the database at this point.
3. **Build real auth and persistence**, per-user API routes, a frontend API client, CORS for 5173 and `.env.example`.
4. **Fix the prototype bugs** (onboarding crash, mobile Log out and navigation, onboarding-on-login) and add the "not a doctor" disclaimer.
5. **Build the daily check-in and AM/PM routine screens** with streaks, so data starts accumulating for trigger detection.
