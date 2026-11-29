# Deployment Guide

## Local Streamlit

Install development requirements and run **streamlit run app.py**. Demo mode works without credentials. Live scholarly discovery requires an internet connection to OpenAlex.

## Local API

Run **uvicorn research_lab.api:app --host 127.0.0.1 --port 8000**. The interactive API documentation is served at **/docs**.

## Docker

Build and start the Streamlit container with **docker compose up --build**. The compose file maps port 8501 for Streamlit and mounts a named volume for the SQLite database.

The Dockerfile starts Streamlit by default. To run the API, override the command with **uvicorn research_lab.api:app --host 0.0.0.0 --port 8000**.

## Environment

Copy .env.example to .env and set only the variables needed. AI_PROVIDER defaults to local. For optional OpenAI synthesis, install the llm extra and set OPENAI_API_KEY and OPENAI_MODEL. Never commit secrets or Streamlit secrets files.

## Production checklist

- Add authentication and role-based authorisation.
- Use per-user or per-tenant storage isolation.
- Use a managed database with migrations and encrypted backups.
- Add HTTPS, rate limiting and request-size limits.
- Configure secret storage outside source control.
- Define retention, deletion and incident-response procedures.
- Review external model-provider data handling before enabling model-assisted synthesis.
- Monitor API errors, latency and external source availability.
