# MedSafe AI

A dark-mode drug-pair interaction demo with a small built-in lookup database.
Unknown pairs are not labeled safe.

> **Important:** This prototype is educational only. Its database is incomplete
> and is not clinically validated. Always consult a pharmacist or doctor.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m uvicorn app:app --reload
```

Open <http://127.0.0.1:8000>.

Run the 10 example lookup checks:

```powershell
py app.py --evaluate
```

The percentage reports lookup agreement with the examples in this demo, not
clinical accuracy.

## Deploy to Vercel

1. Sign in at [Vercel](https://vercel.com/) and choose **Add New → Project**.
2. Import the GitHub repository `abdulrahmansarumo-hub/MedSafeAI`.
3. Keep the detected **FastAPI** framework settings and deploy.
4. Create a project at [Supabase](https://supabase.com/), then copy its project URL
   and anon/publishable key from **Project Settings → API**.
5. In **Vercel → Project → Settings → Environment Variables**, add:
   - `SUPABASE_URL` — the Supabase project URL.
   - `SUPABASE_ANON_KEY` — the Supabase anon/publishable key. Never use the
     service-role key here.
6. In **Supabase → Authentication → URL Configuration**, set the production
   site URL to `https://med-safe-ai-five.vercel.app` and add
   `http://localhost:8000` to the allowed redirect URLs for local development.
   Then redeploy the Vercel project so it receives the environment variables.

Vercel detects the ASGI app in `app.py` and installs dependencies from
`requirements.txt`. Users can create an account with email and password; if
email confirmation is enabled in Supabase, they must confirm it before signing
in. The interaction endpoint validates each session token with Supabase and
rejects unauthenticated requests.

## Local Supabase configuration

Set `SUPABASE_URL` and `SUPABASE_ANON_KEY` in the local terminal environment
before starting Uvicorn. Do not commit credentials or put a service-role key
in the browser or repository.
