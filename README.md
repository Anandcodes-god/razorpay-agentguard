# Razorpay AgentGuard 🛡️

**AI Risk Manager for Autonomous Agents**

AgentGuard is a deterministic-first policy engine that sits between autonomous AI agents and payment execution. It evaluates transactions against human-approved Intent Contracts (budget, category, velocity, merchant and time constraints), then uses an LLM reasoning fallback when a decision needs semantic review.

> **Core principle:** The LLM recommends. The deterministic policy engine authorizes.

## Architecture

- **Backend:** FastAPI, Python, SQLAlchemy, SQLite/async SQLAlchemy, Pydantic
- **Frontend:** React, TypeScript, Vite, Tailwind CSS
- **Agent reasoning:** LangGraph with optional Gemini/OpenAI integrations
- **Payments:** Razorpay SDK integration (disabled in public demo mode)

## Features

- Intent Contracts parsed from natural-language instructions
- Deterministic budget, identity, category, time and velocity checks
- LLM-assisted semantic drift analysis when configured
- Audit timeline and decision lineage
- Five fixed transaction-risk demonstration scenarios
- FastAPI health endpoint and interactive dashboard

## Local development

Run these commands from the repository root.

### Backend

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Create a root `.env` file for optional integrations:

```env
GOOGLE_API_KEY=
OPENAI_API_KEY=
RAZORPAY_KEY_ID=
RAZORPAY_KEY_SECRET=
ADMIN_API_KEY=replace-with-a-long-random-secret
DEBUG=true
DEMO_MODE=false
DATABASE_URL=sqlite:///./agentguard.db
```

### Frontend

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

The Vite development proxy forwards `/api` to `http://127.0.0.1:8000`. The development proxy can read `ADMIN_API_KEY` from the repository-root `.env`; never expose that key through a `VITE_*` variable.

## Public demo deployment

The repository includes a Render Blueprint at `render.yaml` and a Vercel-ready frontend.

### 1. Deploy the API on Render

1. Create a new Blueprint from this GitHub repository.
2. Select branch `deploy/public-demo`.
3. Render reads `render.yaml` from the repository root.
4. After the service is created, open its Environment settings.
5. Set `CORS_ORIGINS` to your exact Vercel origin, for example `https://your-project.vercel.app` (no trailing slash).
6. Wait for the service to deploy. Verify `https://YOUR-API.onrender.com/health` returns JSON with status `ok`.

The Render service starts with:

```bash
pip install -r requirements.txt
uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

### 2. Deploy the frontend on Vercel

1. Import the same repository into Vercel.
2. Select branch `deploy/public-demo`.
3. Set **Root Directory** to `frontend`.
4. Framework preset: **Vite**.
5. Build command: `npm run build`.
6. Output directory: `dist`.
7. Add environment variable `VITE_API_URL` with the Render service origin, e.g. `https://YOUR-API.onrender.com` (no trailing slash).
8. Deploy.

### 3. Verify the public demo

- Open the Vercel URL.
- Enter the control plane and open Dashboard or Simulator.
- The simulator initializes fixed demo fixtures through `POST /api/demo/seed`. This route is idempotent and does not delete existing records.
- Run each of the five scenarios and verify the decisions and audit timeline.
- Confirm the dashboard loads after running scenarios.

## Public demo security boundaries

When `DEMO_MODE=true`:

- Only dashboard reads, idempotent demo initialization, and the fixed scenario-run endpoint are public.
- Agent/contract management and other operator routes remain protected by `ADMIN_API_KEY`.
- Destructive database reset is disabled.
- Real Razorpay order creation is disabled in both simulation and direct assessment flows.
- Do not add `ADMIN_API_KEY`, Razorpay secrets, or LLM API keys to Vercel variables prefixed with `VITE_`. Vite variables are embedded in browser assets.

The free Render service may sleep when idle, so its first request can take longer. Its local SQLite filesystem is not a durable production database and may be reset by redeploys or instance replacement. This setup is intended as an internship/recruiter demo, not production payment processing. For durable data, configure managed PostgreSQL and update `DATABASE_URL`.

## Demo scenarios

1. Normal purchase within contract — expected ALLOW
2. Unknown/unverified agent — expected BLOCK
3. Budget exceeded — expected BLOCK
4. Category drift — expected REVIEW
5. Velocity spike and unusual transaction time — expected REVIEW

## Repository structure

```text
backend/       FastAPI application, policy engine, agents and services
frontend/      React + Vite dashboard and simulator
tests/         Backend integration tests
requirements.txt
render.yaml
```

## Important

The public demo is a controlled simulation. Do not use it to process real payments or handle production credentials. Review the deployment security boundaries before enabling any live payment integration.
