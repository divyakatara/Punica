# Deploying Punica (free tiers)

You will create three things. Do them in this order, because each needs something from the one before.

| What | Where | What it holds |
| --- | --- | --- |
| Database | [Supabase](https://supabase.com) | All the data (PostgreSQL) |
| API | [Render](https://render.com) | The Python backend |
| Website | [Vercel](https://vercel.com) | What people see |

Allow about half an hour. Nothing here needs a credit card. Button names on these sites change from
time to time; if one is worded differently, look for the closest match.

Keep a private note open (not a file in this project) for four values you will collect:
**database URL**, **API address**, **website address**, and your **database password**.

---

## 0. Before you start

1. The code must be on GitHub, in a repository called `punica`. If it isn't yet, see
   [Putting the code on GitHub](#putting-the-code-on-github) at the bottom.
2. Sign up for Supabase, Render and Vercel using **Continue with GitHub** on each. It saves passwords
   and lets them see your repository.

---

## 1. Supabase: the database

1. Go to <https://supabase.com/dashboard> and click **New project**. If asked, create an organisation
   first (any name, Free plan).
2. Fill in:
   - **Project name:** `punica`
   - **Database password:** make a long one using **only letters and numbers** (symbols such as `@`
     or `#` break the URL you build below). Save it in your note.
   - **Region:** `Southeast Asia (Singapore)`. The API will be in Singapore too, so the two are close.
3. If the form shows security options about the **Data API**, turn **off** "Enable Data API" (or
   "Automatically expose new tables"). Punica never uses it.
4. Click **Create new project** and wait until it finishes setting up (a minute or two).
5. Check the Data API is off: **Project Settings** (gear icon) → **Data API** → switch
   **Enable Data API** off and save. If you can't find the switch, carry on: Punica also locks every
   table with row-level security when it creates them.
6. Click **Connect** (top of the page). Choose **Session pooler**. Copy the connection string. It
   looks like:

   ```
   postgresql://postgres.abcdefgh:[YOUR-PASSWORD]@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres
   ```

7. Replace `[YOUR-PASSWORD]` (including the square brackets) with your password, and add
   `?sslmode=require` to the very end. This is your **database URL**. Put it in your note.

> Use the **Session pooler**, not "Direct connection". The direct one does not work from Render.

---

## 2. Render: the API

1. Go to <https://dashboard.render.com>. Click **New** → **Blueprint**.
2. Connect your GitHub account if asked, and pick the `punica` repository. Render reads the file
   `render.yaml` in it, which describes the service.
3. Give the blueprint a name (`punica`). Render asks for the values it can't know:

   | Name | What to paste |
   | --- | --- |
   | `DATABASE_URL` | Your database URL from step 1 |
   | `ALLOWED_ORIGINS` | For now: `http://localhost:5173` (you replace it in step 4) |
   | `VAPID_PUBLIC_KEY` | From `backend/.env` on your computer (see note below) |
   | `VAPID_PRIVATE_KEY` | From `backend/.env` on your computer |
   | `VAPID_SUBJECT` | `mailto:` followed by an email address you're happy for push services to see |

   The three `VAPID` values are only for push reminders. Open `backend/.env` in VS Code and copy what
   follows the `=` on each line. If there are none, run `python -m scripts.generate_vapid_keys` from
   the `backend` folder first. You may leave all three empty.

4. Click **Apply** (or **Deploy Blueprint**). The first build takes several minutes. Open the
   `punica-api` service and watch **Logs**. You want to see lines beginning `Running upgrade`, then
   `Uvicorn running`, and a green **Live** badge.
5. Copy the address at the top of the service page, like `https://punica-api.onrender.com`. This is
   your **API address**. Open it with `/health` on the end: you should see `{"status":"ok"}`.

---

## 3. Vercel: the website

1. Go to <https://vercel.com/new>. Find the `punica` repository and click **Import**.
2. Next to **Root Directory** click **Edit**, choose the `frontend` folder, and confirm.
   **Framework Preset** should now say **Vite**.
3. Open **Environment Variables** and add one:

   | Key | Value |
   | --- | --- |
   | `VITE_API_URL` | Your API address, with **no slash at the end** |

4. Click **Deploy**. When it finishes, copy the address of the site, like
   `https://punica-xyz.vercel.app` (use the short one under **Domains**). This is your
   **website address**.

---

## 4. Let the website talk to the API

1. In Render, open `punica-api` → **Environment**.
2. Edit `ALLOWED_ORIGINS` and set it to your website address, with no slash at the end. To keep local
   development working too, you can list both, separated by a comma:

   ```
   https://punica-xyz.vercel.app,http://localhost:5173
   ```

3. Click **Save, rebuild, and deploy** (or **Save changes**, then **Manual Deploy**). Wait for **Live**.

---

## 5. Add the demo account

This runs on **your computer** and writes to the online database. (Render's free plan has no terminal.)

In VS Code, open a terminal and run:

```powershell
cd d:\Projects\skincare_new\backend
.\.venv\Scripts\python.exe -m scripts.seed_deployed_demo
```

When it asks, paste your **database URL** and press Enter. Nothing appears as you paste; that is on
purpose. It takes a minute or two and ends with:

```
Done. Demo login: demo@punica.app / punica-demo
```

Run the same command whenever you want the demo refreshed. Its history ends on the day you run it, so
do this shortly before showing Punica to anyone.

---

## 6. Check it works

1. Open your website address. The first request after a quiet spell can take **up to a minute**.
2. Log in as `demo@punica.app` / `punica-demo`.
3. Look at **Today**, **Shelf** and **Insights**. Insights should show two suspects.
4. Put your website address in `README.md` where it says **Live demo**, then commit and push.

---

## If something goes wrong

| What you see | Likely cause and fix |
| --- | --- |
| Website says "Can't reach Punica's server" | The API is waking up (wait a minute and retry), or `VITE_API_URL` is wrong. After changing it in Vercel you must **Redeploy**. |
| Same message, and the API's `/health` works | `ALLOWED_ORIGINS` doesn't exactly match the website address. |
| Render logs: `password authentication failed` | Wrong password in `DATABASE_URL`, or `[YOUR-PASSWORD]` left in. |
| Render logs: `Network is unreachable` | You used the direct connection. Use the **Session pooler** string. |
| Refreshing a page on the website gives 404 | Vercel's Root Directory isn't `frontend`. |
| Seed script: "The tables are not there yet" | Render hasn't finished its first deploy. |
| Supabase project says **Paused** | Free projects pause after about a week unused. Click **Restore**. |

## What the free tiers mean in practice

- **The API sleeps** after about 15 minutes without visitors. **Push reminders are therefore not
  dependable on the free plan**, because the daily check only runs while it is awake. A paid instance
  fixes this.
- **The demo account is public.** Anyone can log in and change it, and products they add appear in the
  shared catalog. Re-run step 5 to reset the account.
- **There is no rate limiting or catalog moderation.** Fine for showing your work; fix both before
  inviting real users.
- Chat and label scanning give clearly marked demo answers unless you add `AI_PROVIDER` and an API key
  in Render's **Environment** tab. That costs money per use, so think twice with a public demo login.

## Updating later

Push to GitHub. Render and Vercel redeploy by themselves, and database changes are applied when the
API starts.

---

## Putting the code on GitHub

This is already done: the code is in the private repository
<https://github.com/divyakatara/Punica>, and `git push` sends new commits there. The commands below are
only for recreating it under another account. In that case, first run `git remote remove origin`.
With the [GitHub CLI](https://cli.github.com) signed in to that account (`gh auth status`):

```powershell
cd d:\Projects\skincare_new
gh repo create punica --private --source . --remote origin --push
```

Without it: create an empty repository named `punica` at <https://github.com/new> (no README, no
licence), then:

```powershell
cd d:\Projects\skincare_new
git remote add origin https://github.com/YOUR-GITHUB-NAME/punica.git
git push -u origin main
```
