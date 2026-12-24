# Security

## Public repository rules

- Never commit API keys, tokens, cookies, private keys, environment secrets, consent documents, private datasets, or personal information.
- Never commit private voice recordings. Use temporary processing and deletion.
- Use least-privilege workflow permissions.
- Do not run untrusted pull-request code with privileged secrets. The AI worker workflow is manually dispatched only.
- Agents must use isolated branches and pull requests. Direct unreviewed pushes to `main` are prohibited.

## Voice safety

Voice cloning requires documented speaker authorization. The API requires a consent flag, validates WAV input, supports only registered adapters with approved licenses and verified Telugu capability, and returns `503` when no verified adapter exists.

## Scanning

Run:

```bash
python scripts/secret_scan.py .
```

CI also runs `pip-audit` and `npm audit`, alongside the repository secret scanner.

## Audit privacy

The audit logger redacts values whose keys contain `key`, `token`, `secret`, `password`, or `cookie`. Provider response bodies are not written to workflow output.
