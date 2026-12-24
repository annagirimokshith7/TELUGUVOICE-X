# TELUGUVOICE-X

TELUGUVOICE-X is a zero-cost, GitHub-backed autonomous development factory and a reference-based Telugu text-to-speech framework.

The authoritative specification is [docs/PROJECT_BOOK.md](docs/PROJECT_BOOK.md). The architecture is shown in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Included

- Bounded orchestration, task graphs, retries, approvals, SQLite state, checkpoints, and sanitized audit logs
- Free-only provider policy with disabled-by-default OpenRouter and Groq adapters
- FastAPI control plane and React dashboard
- WAV validation, normalization, Telugu text validation, consent checks, and verified-adapter registry
- GitHub Actions quality, security, integration, orchestrator, worker, recovery, maintenance, release, and manual dashboard deployment workflows

## Quickstart

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest
uvicorn backend.app.main:app --reload
```

Dashboard:

```bash
cd frontend
npm ci
npm test
npm run build
VITE_API_URL=http://127.0.0.1:8000 npm run dev
```

See [docs/INSTALLATION.md](docs/INSTALLATION.md) and [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Current limitations

- No verified free AI provider is enabled, so external agent generation remains blocked pending manual eligibility verification.
- No verified Telugu TTS model is registered, so synthesis returns `503` until model, license, capability, and lawful audio are verified.
- Managed Mistral Studio deployment is unavailable on the current Free plan.
- GitHub Pages deployment requires manual dispatch and repository configuration.

Current evidence is recorded in [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) and [reports/final_implementation_report.md](reports/final_implementation_report.md).
