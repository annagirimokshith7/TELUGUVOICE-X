# Automatic local updater

Run one command from the cloned repository:

```bash
python scripts/auto_update.py
```

The launcher performs the complete local workflow:

1. Checks the latest GitHub release using `gh api` when available, with an HTTPS API fallback.
2. Downloads `teluguvoice-x.zip` into `.auto-update/downloads` and verifies the SHA-256 digest supplied by GitHub.
3. Extracts it into `.auto-update/releases/<tag>` with path-traversal and symbolic-link protection.
4. Runs the release's own `scripts/bootstrap.py`, creating its virtual environment, dependencies, tests, frontend build, and caches inside that release folder.
5. Starts the API and dashboard only on `127.0.0.1` at ports `8000` and `5173`.
6. Checks for a newer release every 300 seconds. A verified newer release replaces the running isolated copy after its bootstrap and checks pass.

Press `Ctrl+C` to stop the application and updater.

## Options

```bash
python scripts/auto_update.py --check-only
python scripts/auto_update.py --interval 60
```

`--check-only` performs no download, installation, or startup. `--interval` changes the update-check period and must be at least one second.

## Isolation boundary

- The original cloned source files are not rewritten.
- Updates, virtual environments, `node_modules`, pip/npm caches, and Hugging Face caches are created under `.auto-update` or the selected isolated release folder.
- No system-wide Python or Node.js installation is changed.
- API and dashboard listeners are loopback-only; no public listener or tunnel is created.
- If a new release cannot be downloaded, verified, installed, or started, the previous application is left running when it is still available.

When you run the script on your computer, it writes inside your project's `.auto-update` folder. The sandbox cannot perform that local installation for you.

## Prerequisites

- Python 3.11 or newer
- Node.js and npm supported by `frontend/package.json`
- GitHub CLI is optional but recommended for authenticated release checks
- `GITHUB_TOKEN` may be supplied through your secret manager for additional API rate-limit capacity; it is never printed by the launcher
