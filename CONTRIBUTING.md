# Contributing to Razorpay AgentGuard

Thank you for your interest in improving Razorpay AgentGuard. Contributions are welcome through focused issues and pull requests.

## Project principles

- Keep the deterministic policy engine authoritative. LLM output is advisory and must never override an ALLOW, REVIEW, or BLOCK policy result.
- Preserve safe failure behaviour: provider errors or malformed LLM output must not bypass policy checks.
- Do not enable live payment execution in the hosted demo.
- Never commit credentials, API keys, customer data, database files, or local environment files.
- Keep changes scoped, documented, and covered by tests where practical.

## Before opening an issue

Search existing issues and pull requests first. For a bug report, include:
- A concise description and expected versus actual behaviour.
- Reproduction steps and the affected endpoint or scenario.
- Relevant sanitized logs, stack traces, and environment details.
- Confirmation that no secrets or personal payment data are included.

For feature proposals, describe the problem, intended behaviour, alternatives considered, and any security or policy implications.

## Development setup

Requirements: Python 3.11+, Node.js (LTS), and npm.

```bash
git clone https://github.com/Anandcodes-god/razorpay-agentguard.git
cd razorpay-agentguard

python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
pip install pytest
```

Create a root `.env` for local backend settings. Use dummy credentials or omit optional provider credentials when working on deterministic policy code. Never commit `.env`.

Run the backend from the repository root:

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Run the frontend in a second terminal:

```bash
cd frontend
npm ci
# Create .env.local with VITE_API_URL=http://127.0.0.1:8000
npm run dev
```

## Validation

Run deterministic policy tests:

```bash
pytest -q tests/test_engine.py tests/test_rules.py
```

Build the frontend:

```bash
cd frontend
npm ci
npm run build
```

GitHub Actions runs these checks on pushes to `main` and on pull requests. The full integration test module may require a separately configured database and LLM/provider setup; do not add provider secrets to CI just to make a test pass. Prefer mocks and isolated test databases for new integration coverage.

## Pull request process

1. Create a feature branch from the latest `main`, for example `feat/clear-description` or `fix/policy-edge-case`.
2. Make one coherent change per pull request where possible.
3. Add or update tests and documentation.
4. Run the relevant validation commands locally.
5. Open a pull request against `main` and describe:
   - The problem and proposed change.
   - Implementation details and any API or configuration changes.
   - Tests run and their results.
   - Security, privacy, and payment-execution implications.
6. Keep the PR focused and respond to review feedback.

Do not merge a change that weakens policy enforcement, exposes secrets, or enables live payment side effects in the public demo.

## Security reports

Do not disclose exploitable vulnerabilities, credentials, or sensitive logs in public issues. Use GitHub's private vulnerability reporting for this repository if enabled; otherwise contact the repository maintainer privately before publishing details.

## License

By contributing, you agree that your contributions are submitted under the repository's MIT License.
