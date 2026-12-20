# Deployment Guide - Urban Flood Nowcasting System

This project deploys cleanly as two services:

| Part | Platform | Type |
|---|---|---|
| Frontend (`frontend/`) | Vercel | Static Vite build |
| Backend (`backend/`) | Render | Python web service (FastAPI + Uvicorn) |
| Database | SQLite file on the Render service | Auto-seeded on first boot |

The files prepared for this setup are:

- `frontend/vercel.json` - SPA rewrites so React Router pages survive a refresh.
- `frontend/.env.example` - documents `VITE_API_URL`.
- `render.yaml` - Render Blueprint for the backend.
- `backend/app/services/seed.py` - seeds zones, drainage and rainfall when the database is empty.

---

## 0. Push the project to GitHub

Both platforms deploy from a Git repository.

```bash
git add .
git commit -m "Deployment configuration for Vercel and Render"
git push origin main
```

---

## 1. Deploy the backend on Render

1. Sign in at https://render.com and choose **New -> Web Service**.
2. Connect the GitHub repository that contains the project.
3. Fill the form:
   - **Name:** `urban-flood-api`
   - **Root Directory:** `backend`
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/health`
   - **Plan:** Free
4. Add environment variables:
   - `PYTHON_VERSION` = `3.11.9`
   - `SECRET_KEY` = a long random string (do not keep the default)
   - `FRONTEND_ORIGINS` = `https://your-frontend.vercel.app,http://localhost:5173,http://localhost:5174`
5. Press **Create Web Service** and wait for the build.

On first boot the backend creates the tables and seeds the Delhi/NCR dataset automatically. Verify with:

```
https://urban-flood-api.onrender.com/health      -> {"status":"healthy"}
https://urban-flood-api.onrender.com/docs        -> interactive API documentation
```

> Alternatively, commit `render.yaml` and use **New -> Blueprint**; Render reads the same settings from the file.

### Free-tier notes

- The free service sleeps after inactivity; the first request afterwards takes up to a minute to wake it.
- The disk is ephemeral: a redeploy resets the SQLite database (it is re-seeded automatically). For persistent data, attach a Render Disk and set `DATABASE_URL=sqlite:////var/data/urban_flood.db` (adjust the mount path), or migrate to PostgreSQL.

---

## 2. Deploy the frontend on Vercel

1. Sign in at https://vercel.com and choose **Add New -> Project**.
2. Import the same GitHub repository.
3. Configure:
   - **Root Directory:** `frontend`
   - **Framework Preset:** Vite (build command `npm run build`, output `dist`)
4. Add an environment variable:
   - `VITE_API_URL` = `https://urban-flood-api.onrender.com` (your Render URL)
5. Press **Deploy**.

`frontend/vercel.json` rewrites all routes to `index.html`, so refreshing `/login` or `/appointments` will not produce a 404.

---

## 3. Connect the two services

After Vercel reports the production URL (for example `https://urban-flood.vercel.app`):

1. Return to Render -> your service -> **Environment**.
2. Set `FRONTEND_ORIGINS` to that exact Vercel URL (plus localhost for development).
3. Save; Render redeploys automatically.

The backend also accepts any `https://*.vercel.app` origin through a CORS regex, but listing the exact URL is recommended.

---

## 4. Verify the deployment

1. Open the Vercel URL and register a new account (the first account becomes administrator).
2. Log in; the zone list and map should load from Render.
3. Click a zone in the sidebar; the details popup should show zone, risk, rainfall and drainage data.
4. Press **New Prediction**; the notice should report the number of zones predicted.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Browser console shows a CORS error | Vercel URL not allowed on Render | Add it to `FRONTEND_ORIGINS` and redeploy |
| API requests go to the Vercel domain | `VITE_API_URL` missing at build time | Set it in Vercel and redeploy (Vite variables are compiled in) |
| 404 after refreshing a page | SPA rewrite missing | Ensure `frontend/vercel.json` is committed |
| Backend returns 502 on first request | Free Render service was asleep | Wait for the instance to wake and retry |
| Registration works but data disappears later | Ephemeral SQLite on redeploy | Attach a Render Disk or migrate to PostgreSQL |
| Login fails with a server error | `SECRET_KEY` not set or changed between deploys | Set a stable `SECRET_KEY` in Render |
