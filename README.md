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

Vercel detects the ASGI app in `app.py` and installs dependencies from
`requirements.txt`. No environment variables are required.
