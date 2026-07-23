# Deploying the Workforce-administration-portal (Render — free)

This gets you a real public URL like `https://Workforce-administration-portal.onrender.com`
that you can open on any device — perfect for showing your manager without
needing your laptop connected or your dev server running.

**Important note on SQLite + free hosting:** Render's free web services use
temporary disk storage — every time the app restarts (which happens after
inactivity on the free tier), the SQLite database and uploaded photos reset
to whatever was last committed to GitHub. This is FINE for a demo (you control
when it restarts by visiting the site), but not for a real production app
with real company data. If you eventually need permanent storage, look into
Render's paid "Persistent Disk" add-on, or switch to a hosted Postgres
database (Render offers a free Postgres tier too).

---

## Step 1 — Push the project to GitHub

1. Create a free GitHub account if you don't have one: https://github.com
2. Create a new repository (e.g. `Workforce-administration-portal`) — keep it Public
   or Private, both work with Render's free tier.
3. In VS Code terminal, inside your project folder:
   ```
   git init
   git add .
   git commit -m "Initial commit - Workforce-administration-portal"
   git branch -M main
   git remote add origin https://github.com/<your-username>/Workforce-administration-portal.git
   git push -u origin main
   ```

## Step 2 — Create a Render account & new Web Service

1. Go to https://render.com and sign up (you can sign up directly with GitHub).
2. Click **New +** → **Web Service**.
3. Connect your GitHub account and select the `Workforce-administration-portal` repo.
4. Fill in these settings:
   - **Name:** `Workforce-administration-portal` (or anything you like — this becomes
     part of your URL)
   - **Region:** choose the one closest to you (e.g. Singapore)
   - **Branch:** `main`
   - **Runtime:** Python 3
   - **Build Command:**
     ```
     pip install -r requirements.txt
     ```
   - **Start Command:**
     ```
     gunicorn "app:create_app()" --bind 0.0.0.0:$PORT
     ```
   - **Instance Type:** Free

5. Click **Advanced** and add an environment variable:
   - Key: `SECRET_KEY`
   - Value: any long random string (e.g. generate one at
     https://randomkeygen.com and paste it in) — this secures login sessions.

6. Click **Create Web Service**. Render will install dependencies and start
   your app. This takes 2–5 minutes on first deploy.

## Step 3 — Seed the database on the live server

Once deployed, the database is empty (no admin login yet). Render gives you
a "Shell" tab for your service:

1. Go to your Web Service page on Render → click the **Shell** tab.
2. Run:
   ```
   python seed_data.py
   ```
3. This creates the admin login, HR viewer login, departments, and sample
   employees — exactly like it does locally.

## Step 4 — Open your live app

Render shows your URL at the top of the service page, something like:
```
https://Workforce-administration-portal.onrender.com
```

Open it, log in with `admin` / `Admin@123`, and you have a live demo you can
send to your manager as a link.

**Tip:** Free tier services "sleep" after 15 minutes of no traffic and take
~30–60 seconds to wake up on the next visit. Open the link yourself a minute
or two before your actual demo so it's already awake.

---

## Alternative: PythonAnywhere (better if you want the data to persist)

PythonAnywhere's free tier gives you actual persistent storage (no reset on
restart), which is nicer for a portfolio piece you'll revisit over time.
The tradeoff is the setup is a bit more manual (WSGI config file instead of
a Procfile). If you want, ask me and I'll write the PythonAnywhere-specific
version of this guide too — the Flask code itself doesn't need to change.
