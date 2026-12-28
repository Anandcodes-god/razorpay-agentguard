# Razorpay AgentGuard — Architecture

## Purpose

Razorpay AgentGuard is a policy-first control layer for evaluating payment requests initiated by autonomous agents. It checks each request against the human-approved intent contract and agent authorization context, records the evidence, and returns a deterministic policy decision.

The application combines deterministic rules with optional LLM-assisted investigation. **The LLM is advisory; the deterministic policy gate is authoritative.**

## High-level components

```mermaid
flowchart TD
    H[Human principal / approved intent] --> API[FastAPI API]
    A[Agent payment request] --> API
    API --> DB[(SQLAlchemy data layer)]
    API --> G[LangGraph investigation workflow]
    G --> V[Agent verification]
    V --> I[Intent and contract checks]
    I --> S[Transaction signals]
    S --> L[Optional LLM risk analysis]
    L --> P[Deterministic policy gate]
    P --> D[ALLOW / REVIEW / BLOCK]
    P --> AU[Audit timeline]
    D --> UI[React dashboard and simulator]
    AU --> UI
    DB --> G
```

## Request evaluation sequence

1. **Agent verification:** check that the agent exists and is verified.
2. **Principal and authorization:** check human-principal binding and authorization expiry.
3. **Intent contract:** load the agent's active contract, including purpose, allowed categories, and monetary thresholds.
4. **Transaction signals:** inspect amount, category, merchant, confirmation threshold, transaction history/velocity, and time-related rules.
5. **LLM investigation (optional):** send structured evidence to the configured Gemini or OpenAI model for a narrative, risk factors, reasoning, recommendation, and confidence. Provider failure or malformed output is handled as an unavailable AI analysis; it does not authorize a transaction.
6. **Policy gate:** evaluate deterministic rules and assign the final decision.
7. **Audit persistence:** store the assessment and ordered audit events for the UI.

## Deterministic policy semantics

The policy engine groups rules into hard-block checks and review checks.

### Hard-block checks

- Agent is not verified.
- Agent authorization is expired.
- No verified human principal is bound.
- Transaction amount exceeds the intent maximum or the required intent is missing.
- Merchant is explicitly blocked.

### Review checks

- Transaction category does not match the allowed intent categories.
- Merchant is not allowlisted when an allowlist is configured.
- Human confirmation threshold is exceeded.
- Transaction velocity is anomalous.
- Transaction occurs at an unusual time.

### Decision precedence

```text
If any hard-block check fails: BLOCK
Else if any review check fails: REVIEW
Else: ALLOW
```

This precedence is implemented in `backend/policy/engine.py`. LLM recommendations do not replace this policy result.

## LLM integration

The LLM client is implemented in `backend/services/llm_client.py`. Provider selection and model/API-key configuration are loaded from environment settings. LangGraph nodes assemble context and invoke the risk analysis workflow.

Monetary values are stored internally in paise. The risk-analysis context includes explicitly converted INR fields so that human-readable analysis uses rupees correctly. The model is instructed to distinguish raw paise values from converted INR values.

The LLM response is validated as structured JSON before it is passed to the assessment flow. If the provider is unavailable or returns malformed output, the application records an unavailable-analysis fallback. The deterministic policy gate still produces the final decision.

## Audit trail

The assessment pipeline builds an ordered timeline of checks and decision events. The frontend presents those events as a chronological audit trail, including agent verification, authorization, intent loading, amount/category/velocity/merchant checks, LLM analysis status, and the final policy gate.

Audit entries are useful for demonstration and debugging. A production compliance system would require additional controls for tamper resistance, retention, access control, and independently verifiable event integrity.

## Data model and persistence

SQLAlchemy models represent agents, intent contracts, transactions, risk assessments, and audit logs. SQLite is the default development database. The deployment configuration should use a managed persistent database before any production workload; ephemeral free-tier filesystem persistence must not be assumed.

## Public demo safeguards

When `DEMO_MODE=true`:

- The simulator endpoint is available for the public predefined scenarios.
- Demo seeding is idempotent and does not delete existing records.
- The destructive development seed/reset route is disabled.
- Live Razorpay order creation is disabled in the demo flow.
- Protected administrative API routes remain guarded by the backend admin key.

The frontend must never receive the backend admin key or provider API keys. CORS origins should be restricted to the intended frontend origin.

## Technology choices

- **Frontend:** React, TypeScript, Vite, Tailwind CSS.
- **API:** Python and FastAPI.
- **Workflow orchestration:** LangGraph.
- **LLM providers:** Gemini or OpenAI via LangChain integrations.
- **Persistence:** SQLAlchemy with SQLite as the default.
- **Deployment:** Vercel frontend and Render backend.

## Current limitations and production requirements

AgentGuard is a working demonstration and research prototype, not a certified production payment gateway or complete agent-security platform. Before production use, the system would need:

- A documented threat model and independent security review.
- Strong agent identity, delegated authorization, key rotation, and principal authentication.
- Durable database infrastructure, backups, retention policies, and migrations.
- Rate limiting, abuse prevention, structured monitoring, alerting, and incident response.
- Robust provider retries, timeouts, token/cost controls, and evaluation of LLM failure modes.
- End-to-end integration tests against a controlled payment-provider sandbox.
- Explicit human approval and operational procedures for REVIEW outcomes.
- Verification that every payment execution path enforces the policy gate before any payment side effect.
