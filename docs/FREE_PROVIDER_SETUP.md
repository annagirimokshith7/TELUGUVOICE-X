# Free provider setup

Both provider adapters are disabled by default in `config/providers.yaml`.

A route may be enabled only after all of these are true:

1. The exact model and endpoint are documented as free for the intended use.
2. The account and model eligibility have been manually verified.
3. The credential is stored in GitHub Actions secrets or Mistral Studio workspace secrets.
4. `enabled: true` and `free_eligible: true` are set explicitly in configuration.
5. A model is selected; an empty model never enables a route.

Unknown quota values remain `UNKNOWN`. The router applies conservative throttling and never invents limits.

Never paste credentials into the repository, dashboard code, logs, audit events, or pull requests. A `402` response disables the provider. A `401` or `403` response requires credential or eligibility review. Paid fallback is blocked by `ZeroBillingPolicy` and cannot be enabled through dashboard settings.
