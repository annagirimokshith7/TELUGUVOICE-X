# Installation

## Prerequisites

- Python 3.11 or newer
- Node.js 22.22.2+, 24.15+, or 26+ for the current frontend toolchain
- GitHub CLI for repository automation

## Bootstrap

Run from the repository root after cloning or downloading the repository. Downloads do not execute installation code automatically.

```bash
python scripts/bootstrap.py
```

The installer is idempotent. It creates `.venv` when needed, installs the project, test tools, and TTS runtime using `config/constraints.txt`, runs `npm ci` in `frontend/`, and then executes the secret scan, Python tests, `pip-audit`, frontend tests, `npm audit`, and the production build.

For installation without verification:

```bash
python scripts/bootstrap.py --skip-verify
```

To upgrade dependencies within the declared version ranges and refresh the pins:

```bash
python scripts/bootstrap.py --update
```

Updates are never performed implicitly by the default install.

## Windows

- `scripts\bootstrap.bat` installs and verifies everything. Pass `--skip-verify` for installation only or `--update` for an explicit upgrade.
- `scripts\start.bat` launches the isolated automatic updater, which starts the FastAPI server and React dashboard on loopback.
- `scripts\update.bat` performs an explicit dependency upgrade and full verification.

These are Windows wrappers around `scripts/bootstrap.py`; they do not duplicate dependency logic.

## Automatic local update and start

Run `python scripts/auto_update.py` to check for a newer release, verify and install it in an isolated `.auto-update` folder, and start the app on loopback. Use `--check-only` for a download-free status check. See [AUTO_UPDATE.md](AUTO_UPDATE.md) for isolation and recovery behavior.

## Manual setup

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test,tts]' pip-audit
python -m pytest
python scripts/tts_smoke.py --voice female
```

The smoke test downloads the official ONNX model on first use and writes a Telugu WAV to the system temporary directory. See [TTS_MODELS.md](TTS_MODELS.md) for license and verification details.

Frontend:

```bash
cd frontend
npm ci
npm test
npm run build
```

## Run locally

Start the API:

```bash
.venv/bin/python -m uvicorn backend.app.main:app --reload
```

Start the dashboard in another terminal:

```bash
cd frontend
VITE_API_URL=http://127.0.0.1:8000 npm run dev
```

The API is available at `http://127.0.0.1:8000/docs`.

## Configuration

Copy `.env.example` values into your secret manager, not into source control. Provider routes remain disabled until free eligibility is explicitly verified. See [FREE_PROVIDER_SETUP.md](FREE_PROVIDER_SETUP.md).
