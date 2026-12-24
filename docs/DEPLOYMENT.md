# Deployment

## Zero-cost path

- GitHub Actions runs tests, security checks, orchestrator smoke execution, and manually dispatched workers.
- GitHub Pages can host the static dashboard after manual approval through `deploy-dashboard.yml`.
- The FastAPI backend requires a separate persistent self-hosted host. GitHub Pages cannot run it.
- No managed Mistral Studio workflow or app deployment is available on the current Free plan because managed deployment quota is zero.

## GitHub Pages

1. In GitHub, open repository **Settings → Pages**.
2. Set source to **GitHub Actions**.
3. Manually dispatch `deploy-dashboard.yml` after release gates pass.
4. Verify the deployed static dashboard and its API configuration.

The workflow has no automatic push trigger. Deployment requires explicit dispatch.

## One-click download

Update `release.tag` with a new version, such as `v0.1.0`, and merge it through a pull request. When the change reaches `main`, `release-download.yml` runs automatically, archives the tracked source as `teluguvoice-x.zip`, and creates a GitHub release asset. The dashboard **Downloads** tab lists the latest release assets through `/api/downloads`.

Manual dispatch remains available as a fallback with an optional tag input.

## Branch protection

Protect `main` and require pull request review and successful quality checks. Never force-push over protected branches. Roll back by restoring the previous known-good commit through an audited pull request.
