# Razorpay AgentGuard

**A policy-first security and risk-control layer for payments initiated by autonomous AI agents.**

Razorpay AgentGuard evaluates an agent's payment request against a human-approved intent contract before a payment can proceed. It combines deterministic authorization rules, transaction-risk signals, optional LLM-assisted investigation, and a step-by-step audit trail.

> **Core design principle: The LLM investigates and explains. The deterministic policy engine makes the final ALLOW, REVIEW, or BLOCK decision.**

## Live demo

- **Frontend:** https://razorpay-agentguard-frontend.vercel.app
- **Backend API:** https://razorpay-agentguard-api.onrender.com
- **Health check:** https://razorpay-agentguard-api.onrender.com/health

The hosted application is configured as a public demonstration. Demo mode uses seeded/sample transactions and does not create live Razorpay orders. Do not submit real payment credentials or sensitive customer data to the demo.

## Why AgentGuard?

Autonomous agents can initiate actions at machine speed, but a payment authorization should remain bounded by the human's original instructions. A conventional payment integration may authenticate an API request without fully evaluating whether the agent, merchant, amount, category, timing, and transaction pattern are consistent with the user's intent.

AgentGuard provides a control layer between an agent and payment execution. It aims to answer:

- Is this agent registered, verified, and currently authorized?
- Is a verified human principal associated with the agent?
- Does the payment fit the active intent contract and spending limits?
- Is the merchant or category permitted?
- Does the transaction require human confirmation?
- Is the agent exhibiting abnormal transaction velocity or timing?
- What evidence supports the final policy decision?

## How it works

1. **Human intent:** A human instruction is represented as an intent contract containing a purpose, allowed categories, amount limits, and merchant constraints.
2. **Agent verification:** Agent identity, verification status, principal binding, and authorization expiry are checked.
3. **Transaction evaluation:** The policy engine evaluates hard-block conditions and review signals, including amount, merchant, category, confirmation threshold, velocity, and time-of-day rules.
4. **LLM-assisted investigation:** Where enabled, a LangGraph workflow uses an LLM (Gemini or OpenAI, depending on configuration) to interpret transaction context and provide an explanatory risk assessment. LLM output is advisory; it cannot override the policy gate.
5. **Final policy gate:** Deterministic priority is applied: any BLOCK condition results in BLOCK; otherwise any REVIEW signal results in REVIEW; otherwise the result is ALLOW.
6. **Audit trail:** The application records the checks, evidence, LLM analysis status, and final policy decision for inspection in the dashboard.

### Decision semantics

| Decision | Meaning |
|---|---|
| **ALLOW** | The deterministic checks passed and no review signal requires escalation. |
| **REVIEW** | No hard-block condition was found, but a risk signal requires additional review. |
| **BLOCK** | A hard authorization or policy condition failed. |

The LLM is not the authorization authority. If the LLM provider is unavailable or returns invalid output, the deterministic policy decision remains available and the UI reports that the AI analysis could not be completed.

## Features

- **Agent identity and authorization checks:** verification status, principal binding, and authorization expiry.
- **Intent contracts:** human-approved purpose, categories, amount ceilings, and merchant constraints.
- **Deterministic policy engine:** explicit BLOCK, REVIEW, and ALLOW rules with clear precedence.
- **Transaction-risk signals:** amount-limit checks, merchant/category matching, confirmation thresholds, transaction velocity, and time-of-day checks.
- **LLM-assisted risk analysis:** contextual narrative, reasoning, risk factors, recommendation, and confidence when provider output is available and valid.
- **Audit timeline:** ordered decision steps and supporting evidence.
- **Dashboard:** agent and assessment summaries.
- **Scenario simulator:** five repeatable scenarios for demonstrating expected policy outcomes.
- **Demo safeguards:** public demo seeding is non-destructive; destructive database reset is disabled in demo mode; live Razorpay order creation is disabled in demo mode.

## Demo scenarios

| # | Scenario | Expected decision | What it demonstrates |
|---:|---|---|---|
| 01 | Normal purchase | **ALLOW** | Verified agent, matching intent, amount within limit, normal activity. |
| 02 | Unknown agent | **BLOCK** | Unverified agent and missing trusted principal/authorization context. |
| 03 | Budget exceeded | **BLOCK** | Transaction exceeds the intent contract's amount ceiling. |
| 04 | Category drift | **REVIEW** | Transaction category does not match the human-approved intent. |
| 05 | Velocity spike | **REVIEW** | Abnormally frequent transactions require review even when amount/category checks pass. |

These are demonstration fixtures, not a substitute for adversarial testing or production validation.

## Architecture

```text
React + Vite frontend
        |
        | HTTP / JSON
        v
FastAPI application
        |
        +---- Agent, contract, dashboard and simulation APIs
        |
        +---- LangGraph investigation workflow
        |          |
        |          +---- Gemini or OpenAI provider (optional)
        |
        +---- Deterministic policy engine
        |
        +---- SQLAlchemy data layer
                   |
                   +---- SQLite by default
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the workflow and design decisions. See the [API reference](docs/API.md) for endpoints and authentication details.

### Technology stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS, Framer Motion, Lucide |
| Backend | Python, FastAPI, Pydantic |
| Agent orchestration | LangGraph |
| LLM integration | LangChain Google GenAI / LangChain OpenAI |
| Persistence | SQLAlchemy, SQLite (default configuration) |
| Testing | pytest, HTTPX |
| Hosting | Vercel (frontend), Render (backend) |

## Repository layout

```text
.
├── backend/
│   ├── agent/          # LangGraph state, nodes, prompts and workflow
│   ├── api/            # FastAPI routes
│   ├── models/         # Database models
│   ├── policy/         # Deterministic policy rules and gate
│   ├── schemas/        # API request/response schemas
│   ├── seed/           # Demo data and scenarios
│   └── services/       # LLM, audit and Razorpay integrations
├── frontend/
│   └── src/            # React application and simulator
├── tests/              # Policy and API tests
├── ARCHITECTURE.md
├── render.yaml
└── requirements.txt
```

## Run locally

### Prerequisites

- Python 3.11+
- Node.js and npm
- A Gemini or OpenAI API key for live LLM-assisted analysis (optional for deterministic policy evaluation)

### 1. Clone and configure the backend

```bash
git clone https://github.com/Anandcodes-god/razorpay-agentguard.git
cd razorpay-agentguard

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Create a root `.env` file. Never commit this file.

```dotenv
DEBUG=true
DEMO_MODE=false
DATABASE_URL=sqlite:///./agentguard.db

LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.6-flash
GOOGLE_API_KEY=your_gemini_api_key

# Optional alternative provider:
# LLM_PROVIDER=openai
# LLM_MODEL=your_supported_openai_model
# OPENAI_API_KEY=your_openai_api_key

# Required for protected API routes in a local non-demo setup:
ADMIN_API_KEY=replace_with_a_long_random_secret

# Optional local frontend origins:
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

The configured model name must be available to the selected provider. Do not expose provider keys or the backend admin key through any `VITE_*` frontend variable.

### 2. Start the backend

From the repository root:

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

- API root: http://127.0.0.1:8000
- Health: http://127.0.0.1:8000/health
- OpenAPI docs: http://127.0.0.1:8000/docs

### 3. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env.local`:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
```

Then run:

```bash
npm run dev
```

Open the local Vite URL printed in the terminal (normally http://localhost:5173).

## Run tests and build

From the repository root:

```bash
pytest -q
```

Build the frontend:

```bash
cd frontend
npm ci
npm run build
npm run lint
```

Test/build status should be reported from the actual environment where these commands are run; a successful hosted demo does not by itself establish that every automated test passes.

## Deployment

The repository includes a Render Blueprint at `render.yaml` for the FastAPI backend. The frontend is deployed separately from the `frontend/` directory on Vercel.

### Backend (Render)

Configure the service with the repository's Render Blueprint and set:

- `DEMO_MODE=true` for the public demo.
- `DEBUG=false`.
- `CORS_ORIGINS` to the exact deployed frontend origin.
- `GOOGLE_API_KEY` and `LLM_PROVIDER=gemini` if Gemini analysis is enabled.
- Keep `ADMIN_API_KEY` generated and secret.

The demo configuration intentionally prevents live Razorpay order creation and disables destructive database reset. Never put secret values in source control.

### Frontend (Vercel)

Set:

- `VITE_API_URL=https://razorpay-agentguard-api.onrender.com`

Only public, non-secret configuration belongs in frontend environment variables. Never set `VITE_ADMIN_API_KEY`, `VITE_GOOGLE_API_KEY`, or any other secret-bearing `VITE_*` variable.

### Hosting limitations

The current demo uses SQLite by default and the free Render instance may spin down when idle. Filesystem/database persistence on ephemeral free hosting should not be assumed. For production use, configure a managed persistent database, durable storage, monitoring, backups, rate limiting, and an appropriate secrets-management strategy.

## Security notes and limitations

- The hosted instance is a demonstration environment, not a production payment authorization service.
- Demo scenarios use seeded data. They do not prove the system is safe against every agent behavior or attack.
- The demo does not create live Razorpay orders.
- The LLM is probabilistic and may be unavailable, delayed, or return invalid output. It is explanatory/advisory only.
- Deterministic rules are only as complete and correct as their configuration and implementation.
- Production deployment requires a threat model, security review, stronger identity and key management, persistent database infrastructure, observability, abuse controls, and integration testing against the target payment workflow.

## Project status

The public demo is deployed at the links above. The five simulator scenarios have been exercised manually and their displayed decisions matched the expected outcomes in the demonstration. This is not a claim that the complete automated test suite, production security review, or live payment integration has been independently certified.

## License

No license has been specified yet. Unless a license is added to this repository, reuse and redistribution are not automatically granted.

## Contributing and quality checks

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow, coding principles, and pull-request checklist. The [GitHub Actions CI workflow](.github/workflows/ci.yml) runs deterministic backend policy tests and a frontend production build on pushes and pull requests targeting `main`.
