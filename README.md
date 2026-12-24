# TELUGUVOICE-X

TELUGUVOICE-X is a zero-cost, GitHub-backed autonomous development factory and a reference-based Telugu text-to-speech framework.

The authoritative specification is [docs/PROJECT_BOOK.md](docs/PROJECT_BOOK.md). The architecture is shown in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Included

- Bounded orchestration, task graphs, retries, approvals, SQLite state, checkpoints, and sanitized audit logs
- Free-only provider policy with disabled-by-default OpenRouter and Groq adapters
- FastAPI control plane and React dashboard
- WAV validation, normalization, Telugu text validation, consent checks, and verified-adapter registry
- Verified Telugu fixed-voice TTS through the Indic Tiny ONNX adapter, with male/female voices and WAV download
- GitHub Actions quality, security, integration, orchestrator, worker, recovery, maintenance, release, and manual dashboard deployment workflows
- Downloads tab with one-click GitHub release assets

## Quickstart

```bash
python scripts/bootstrap.py
```

The bootstrap command creates `.venv`, installs pinned Python, TTS, and frontend dependencies, and runs tests, builds, and security audits. Use `python scripts/bootstrap.py --skip-verify` for installation only, or `python scripts/bootstrap.py --update` to upgrade dependencies and refresh pins.

Run a real Telugu inference smoke test after installation:

```bash
python scripts/tts_smoke.py --voice female
```

See [docs/TTS_MODELS.md](docs/TTS_MODELS.md) for model research, license evidence, and the remaining reference-cloning verification task.

On Windows, use `scripts\bootstrap.bat` to install, `scripts\start.bat` to launch the isolated automatic updater and app, and `scripts\update.bat` for an explicit dependency upgrade.

For the isolated automatic update-and-start launcher, run:

```bash
python scripts/auto_update.py
```

It checks for releases, verifies and installs updates inside `.auto-update`, and starts only loopback services. See [docs/AUTO_UPDATE.md](docs/AUTO_UPDATE.md).

Run the API:

```bash
.venv/bin/python -m uvicorn backend.app.main:app --reload
```

Run the dashboard:

```bash
cd frontend
VITE_API_URL=http://127.0.0.1:8000 npm run dev
```

See [docs/INSTALLATION.md](docs/INSTALLATION.md) and [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Current limitations

- No verified free AI provider is enabled, so external agent generation remains blocked pending manual eligibility verification.
- Reference-based Telugu voice cloning is not registered yet; ZONOS3-Mini requires a real Telugu inference and quality evaluation before adapter registration.
- Managed Mistral Studio deployment is unavailable on the current Free plan.
- GitHub Pages deployment requires manual dispatch and repository configuration.

Current evidence is recorded in [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) and [reports/final_implementation_report.md](reports/final_implementation_report.md).
