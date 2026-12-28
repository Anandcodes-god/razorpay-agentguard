# API Reference

Base URL for the hosted demo: `https://razorpay-agentguard-api.onrender.com`.

The interactive OpenAPI documentation is available at `/docs` when enabled by the deployment. This document describes the application routes visible in the current backend implementation. Request and response schemas can evolve; use the live OpenAPI schema as the authoritative contract.

## Conventions

- Requests and responses use JSON unless stated otherwise.
- Transaction `amount` values are integer **paise**, not rupees. For example, ₹145.00 is `14500`.
- Agent-authenticated assessments use the `X-Agent-Key` header.
- Administrative routes use `X-API-Key` and are protected by backend middleware.
- Never place `ADMIN_API_KEY`, Razorpay secrets, or LLM provider keys in frontend `VITE_*` variables.

## Public operational endpoints

### GET /health

Returns a lightweight health response.

Example response:

```json
{"status":"ok"}
```

### GET /

Returns service status and version.

### GET /api/dashboard/stats

Returns aggregate assessment counts, amount totals, and recent assessments.

### GET /api/dashboard/agents

Returns registered agents with dashboard statistics.

### POST /api/demo/seed

Available only when `DEMO_MODE=true`. Initializes the fixed demo fixtures if no agents are present. It is idempotent and does not delete existing records.

Example response:

```json
{"message":"Demo data initialized successfully","initialized":true}
```

If demo data already exists, `initialized` is false.

## Demo simulator

### POST /api/simulate/run?scenario_id={1..5}

Available without an admin key only when `DEMO_MODE=true`. Runs one of the five predefined demo scenarios and returns the expected decision, actual policy decision, match result, LLM analysis status/content, and audit timeline.

Scenario IDs:

| ID | Scenario | Expected result |
|---:|---|---|
| 1 | Normal purchase | ALLOW |
| 2 | Unknown agent | BLOCK |
| 3 | Budget exceeded | BLOCK |
| 4 | Category drift | REVIEW |
| 5 | Velocity spike | REVIEW |

Example:

```bash
curl -X POST "https://razorpay-agentguard-api.onrender.com/api/simulate/run?scenario_id=1"
```

The hosted demo does not create live Razorpay orders. LLM analysis is optional; provider failure does not change the deterministic policy decision.

## Agent endpoints

These endpoints require the administrative `X-API-Key` header.

### GET /api/agents

Lists registered agents.

### POST /api/agents

Creates an agent. The request body follows the `AgentCreate` schema exposed by OpenAPI.

### GET /api/agents/{agent_id}

Returns one agent or HTTP 404 if it does not exist.

## Intent contract endpoints

These endpoints require the administrative `X-API-Key` header.

### POST /api/contracts

Creates an intent contract from a raw human instruction. LLM parsing may populate structured fields; defaults are used when parsing is unavailable. An explicitly supplied `max_amount` is in paise and takes precedence.

### GET /api/contracts

Lists intent contracts.

### GET /api/contracts/{contract_id}

Returns one contract or HTTP 404.

## Risk assessment

### POST /api/assess

Submits a transaction for assessment. The request must include `X-Agent-Key`, which is checked against the registered agent.

Request body:

```json
{
  "idempotency_key": "unique-request-001",
  "intent_contract_id": "contract-id",
  "merchant_name": "Example Merchant",
  "merchant_category": "groceries",
  "amount": 14500,
  "currency": "INR",
  "description": "Weekly grocery purchase"
}
```

The `amount` is in paise. The endpoint rejects invalid agent keys and duplicate idempotency keys. The response includes the assessment, deterministic policy decision, and audit timeline. In demo mode this endpoint remains behind administrative API-key middleware; it is not the public simulator route.

## Development-only database reset

### POST /api/seed

Destructive reset/seed endpoint. It is available only when `DEBUG=true` and `DEMO_MODE=false`, and it is also protected by the administrative API key. It is disabled in the hosted demo. Do not expose it in a public environment.

## Authentication and deployment notes

| Route group | Access |
|---|---|
| `/health`, `/` | Public |
| Dashboard GET routes | Public |
| `POST /api/demo/seed` | Public only in demo mode |
| `POST /api/simulate/run` | Public only in demo mode |
| Agent and contract routes | Admin API key |
| `POST /api/assess` | Admin API key in demo mode; also requires `X-Agent-Key` |
| `POST /api/seed` | Admin API key, DEBUG only, and never in demo mode |

The API-key middleware permits CORS preflight `OPTIONS` requests. Configure `CORS_ORIGINS` with the exact trusted frontend origins, comma-separated. Do not use wildcard origins with credentialed access.

## Error handling

Typical status codes include:

- `200`: request completed.
- `401`: missing or invalid administrative or agent key.
- `404`: resource not found or a disabled development/demo route.
- `409`: duplicate idempotency key.
- `500`: unexpected processing failure.
- `503`: required administrative API key is not configured.

Error response bodies generally use FastAPI's `detail` field. Avoid returning raw secrets or sensitive transaction data in logs or issue reports.
