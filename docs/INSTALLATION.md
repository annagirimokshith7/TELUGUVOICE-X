# Installation

## Prerequisites

- Python 3.11 or newer
- Node.js 22.12 or newer for the current frontend toolchain
- GitHub CLI for repository automation

## Backend and tests

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest
```

## Dashboard

```bash
cd frontend
npm ci
npm test
npm run build
```

## Run locally

Start the API:

```bash
uvicorn backend.app.main:app --reload
```

Start the dashboard in another terminal:

```bash
cd frontend
VITE_API_URL=http://127.0.0.1:8000 npm run dev
```

The API is available at `http://127.0.0.1:8000/docs`.

## Configuration

Copy `.env.example` values into your secret manager, not into source control. Provider routes remain disabled until free eligibility is explicitly verified. See [FREE_PROVIDER_SETUP.md](FREE_PROVIDER_SETUP.md).
