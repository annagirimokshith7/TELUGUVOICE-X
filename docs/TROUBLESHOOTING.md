# Troubleshooting

## GitHub push returns 403

Verify that the Mistral GitHub App has this repository selected and has Contents and Pull requests read/write permission. Signing in again alone does not change repository access.

## Provider remains disabled

Check `config/providers.yaml`. Both `enabled` and `free_eligible` must be true, and a model must be selected. Credentials must exist in the environment or secret manager.

## TTS synthesis returns 503

No verified adapter is registered. Register only an adapter with an approved license and verified Telugu capability. Consent and valid WAV input are also required.

## Managed Studio deployment fails

The current Free plan has zero managed workflow and app deployments. Pay-as-you-go or Enterprise is required; enabling paid billing is outside this project's approval.

## Frontend audit fails

Run `npm audit` in `frontend/`, update to patched versions, and rerun tests and the production build. Do not suppress the audit result.
