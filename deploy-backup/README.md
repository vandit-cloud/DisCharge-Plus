# Deploy backup and redeploy runbook

> **Live again since 2026-12-03** on a new Render account: API **https://discharge-api-hpvy.onrender.com**
> (health `/api/health`). `render.yaml` is at the repo root. The table below is the old setup (until 2026-11-29).

The Render service was taken down on 2026-11-29 because the Render account belongs to a client
project and needs a clean workspace. Everything needed to go live again is recorded here.
Secrets are **not** in this folder: the Atlas connection string is in `server/.env` (git-ignored,
commented `ATLAS_URI=` line), and the JWT secret is generated new on each deploy.

## What was live

| Part | Where | URL |
|---|---|---|
| API (Express) | Render, free plan, region Singapore, Blueprint from `render.yaml` | https://discharge-api.onrender.com |
| Web app (React) | Vercel, root `client/` | https://dis-charge-plus.vercel.app |
| Database | MongoDB Atlas, Mumbai, cluster `discharge-cluster`, DB `discharge` | still running, not touched |
| Keep-awake pinger | cron-job.org, GET `/api/health` | turn off / repoint |

## API environment variables

| Key | Value |
|---|---|
| `NODE_ENV` | `production` |
| `MONGODB_URI` | Atlas string from `server/.env` (`ATLAS_URI`), must end in `/discharge` |
| `JWT_SECRET` | any long random string (Render generated it) |
| `JWT_EXPIRES_IN` | `1d` |
| `CLIENT_ORIGIN` | `https://dis-charge-plus.vercel.app,https://localhost` (second one is for the Android APK) |
| `DOSE_GRACE_MINUTES` | `120` |
| `CRON_SCHEDULE` | `*/15 * * * *` |
| `ENABLE_DEMO_TOOLS` | `true` |
| `CLINICIAN_SIGNUP_CODE` | `AIT-HOSPITAL-2026` (empty = clinician sign-up off) |

Build: `npm ci --omit=dev` in `server/`. Start: `npm start`. Health check: `/api/health`.

## Going live again (new account)

1. **Render:** `render.yaml` must be at the repo root (it is, since 2026-12-03), then New → Blueprint → pick the repo.
   (Other hosts: use the build/start commands and variables above.) Pick a region near Mumbai.
2. **Vercel:** set `VITE_API_URL=https://<new-api>/api` and redeploy (Vite bakes it in at build time).
3. **Android:** put the same URL in `client/.env.android`, then `npm run build:android` and rebuild the APK.
4. **cron-job.org:** point the pinger at `https://<new-api>/api/health` (only during demo weeks; it uses free hours).
5. **Docs:** update the Render URL in `docs/SESSION-CONTEXT.md` if it changed.
6. Reseed Atlas 1–2 days before a demo (see `docs/SESSION-CONTEXT.md`).
