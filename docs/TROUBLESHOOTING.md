# Troubleshooting

## GitHub push returns 403

Verify that the Mistral GitHub App has this repository selected and has Contents and Pull requests read/write permission. Signing in again alone does not change repository access.

## Provider remains disabled

Check `config/providers.yaml`. Both `enabled` and `free_eligible` must be true, and a model must be selected. Credentials must exist in the environment or secret manager.

## Dashboard GitHub panels are unavailable

Read-only GitHub panels use GitHub CLI when available and an HTTPS API fallback otherwise. If both are unavailable, the API returns `503` and the dashboard keeps optional panels empty. Workflow dispatch still requires GitHub CLI.

## TTS synthesis returns 503

The requested adapter is not registered or its runtime cannot load. The fixed-voice Indic Tiny adapter is registered; check the server log for model download or runtime errors. Reference-based adapters also require consent and valid WAV input.

## Managed Studio deployment fails

The current Free plan has zero managed workflow and app deployments. Pay-as-you-go or Enterprise is required; enabling paid billing is outside this project's approval.

## Frontend audit fails

Run `npm audit` in `frontend/`, update to patched versions, and rerun tests and the production build. Do not suppress the audit result.
