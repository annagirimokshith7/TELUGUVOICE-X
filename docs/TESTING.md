# Testing

## Commands

```bash
python scripts/bootstrap.py
python -m pytest
python -m pytest tests/integration
python scripts/secret_scan.py .
cd frontend
npm test
npm run build
npm audit
```

## Coverage

Tests cover dependency graphs, bounded concurrency, SQLite state, checkpoints, audit redaction, approvals, retries, provider eligibility, billing restrictions, quota usage, WAV validation, normalization, Telugu text validation, consent, adapter registration, API task flows, settings, approvals, and secret scanning.

Skipped tests must be reported separately. A successful build is not treated as proof of Telugu voice quality. Model quality requires lawful audio and human listening evaluation.
