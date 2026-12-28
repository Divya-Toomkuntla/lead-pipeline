# Lead Automation Pipeline

A webhook service that saves sales leads, blocks duplicates, scores them with AI and syncs them to HubSpot.

## Flow
Lead webhook -> validate -> deduplicate (SQLite) -> Gemini score -> HubSpot contact

Failed calls are retried up to 3 times. `POST /retry` reprocesses leads that still failed.

## Tech
Python, FastAPI, SQLite, Google Gemini API, HubSpot CRM API

## Run (Windows)
    python -m venv venv
    venv\Scripts\python -m pip install -r requirements.txt
    set GEMINI_API_KEY=your_key
    set HUBSPOT_TOKEN=your_key
    set WEBHOOK_SECRET=choose_a_secret
    venv\Scripts\python -m uvicorn main:app --reload

Open http://127.0.0.1:8000/docs, click Authorize and enter your WEBHOOK_SECRET.

## Next
PostgreSQL, so data survives server restarts.

Built with help from Claude.
