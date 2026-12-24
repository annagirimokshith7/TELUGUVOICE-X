# TELUGUVOICE-X Project Book

## 1. Purpose

TELUGUVOICE-X has two connected deliverables:

1. A zero-cost autonomous development factory that decomposes work, runs bounded workers, verifies outputs, and preserves recoverable state.
2. A reference-based Telugu text-to-speech application framework with explicit consent, privacy, validation, evaluation, and safety controls.

The factory is the control plane. GitHub is the durable source of truth. Temporary cloud or self-hosted workers execute tasks. A static dashboard never implies a permanently running backend.

## 2. Non-negotiable constraints

- Execution budget is ₹0. Paid models, paid fallback, automatic purchases, paid GPUs, paid hosting, paid databases, paid CI runners, and credit-card-dependent workflows are prohibited.
- The current Mistral workspace is on the Free plan with pay-as-you-go disabled. Managed Mistral workflow and app deployments therefore have a quota of zero and are not part of the zero-cost deployment path.
- The local computer is not modified. Implementation and tests run only in an isolated sandbox or another explicitly approved environment.
- The GitHub repository is the control plane. Source, sanitized reports, non-sensitive configuration, issues, pull requests, and workflow records are allowed.
- API keys, tokens, cookies, private keys, environment secrets, consent documents, private datasets, and private voice recordings must never be committed.
- Agents work on isolated branches and open pull requests. Unreviewed agent code is not pushed directly to `main`.
- A task is complete only when its required files, tests, and acceptance checks actually pass. A model response alone is not completion.
- Free quotas are not unlimited. When capacity is unavailable, the system preserves state, queues work, records the failure, and pauses safely.
- No agent may recursively create unlimited agents. Logical workers are bounded by configuration, provider capacity, runner capacity, dependencies, and approval policy.
- Telugu support, model licensing, and voice quality must be verified independently. They are never assumed from a model name.

## 3. Architecture

### 3.1 Control plane

- GitHub repository: source, issues, pull requests, artifacts, audit history, and checkpoints.
- GitHub Actions: event-driven build, test, security, release, and maintenance workflows.
- Orchestrator: deterministic task graph, scheduler, leases, retries, quota tracking, checkpoints, and approvals.
- Provider router: explicit free-eligibility checks, conservative throttling, error classification, cooldowns, and no paid fallback.
- Dashboard: React application connected to a real API. GitHub Pages can host only the static frontend.

### 3.2 Execution model

A run starts from a person, a GitHub issue or pull request, a workflow dispatch, or a schedule. The orchestrator creates a task graph. Independent tasks may run concurrently within hard limits. Tasks that modify the same paths are serialized. Each task receives a lease and must return a structured result. The orchestrator verifies the result before marking it complete.

The initial concurrency target is two workers. Higher concurrency requires successful integration tests and explicit configuration changes.

### 3.3 Logical agent roles

| Role | Responsibility |
| --- | --- |
| Principal architect | Architecture, interfaces, consistency, major design review |
| Research agent | Evidence-based research with verifiable sources and licenses |
| Backend agent | FastAPI APIs, validation, services, and backend tests |
| Frontend agent | React dashboard, accessibility, responsive UI, and frontend tests |
| TTS agent | Model adapters, Telugu verification, inference interfaces, and evaluation |
| Audio agent | Audio validation, normalization, preprocessing, and quality checks |
| QA agent | Unit, integration, regression, API, UI, and recovery tests |
| Security agent | Secret scanning, dependency checks, input validation, and privacy checks |
| Documentation agent | Installation, architecture, API, troubleshooting, and release documentation |
| Independent reviewer | Requirements review, duplication detection, and completion verification |

These are logical roles. Creating a role in configuration does not create a continuously running AI process.

## 4. Task protocol

Every task contains:

```json
{
  "task_id": "unique-id",
  "agent_role": "backend",
  "objective": "Implement the assigned module",
  "dependencies": [],
  "allowed_paths": [],
  "deliverables": [],
  "acceptance_criteria": [],
  "test_requirements": [],
  "status": "pending"
}
```

Every worker result contains:

```json
{
  "task_id": "unique-id",
  "status": "completed",
  "files_created": [],
  "files_modified": [],
  "tests_executed": [],
  "tests_passed": [],
  "tests_failed": [],
  "known_limitations": [],
  "next_dependencies": []
}
```

Allowed statuses are `pending`, `queued`, `running`, `completed`, `blocked`, `failed`, `cancelled`, and `awaiting_approval`.

## 5. Provider policy

Every provider adapter implements:

- `check_availability()`
- `check_free_eligibility()`
- `get_rate_limits()`
- `generate()`
- `classify_error()`
- `estimate_usage()`
- `report_usage()`

A provider remains disabled until free eligibility is explicitly verified. Unknown quota values are recorded as `UNKNOWN`; they are never invented. The router uses conservative throttling when exact limits are unavailable.

Error handling:

- `429`: respect retry guidance and apply cooldown.
- `401`: pause the provider and request credential verification.
- `403`: pause and verify account and model eligibility.
- `402`: treat as a billing restriction and disable the route.
- `5xx`: retry conservatively within configured limits.
- Timeout: checkpoint state and retry within configured limits.
- Quota exhaustion: try another verified free route or pause.

No provider failure can activate a paid model or endpoint.

## 6. Persistence and recovery

Small non-sensitive orchestration snapshots use versioned JSON state. SQLite is used for local or test persistence where structured state is needed. GitHub Issues track tasks where appropriate. GitHub Actions artifacts hold temporary non-sensitive outputs.

Each checkpoint records project ID, workflow ID, phase, completed tasks, pending tasks, failed tasks, agent assignments, commit SHA, last successful test run, provider status, timestamp, and resume instructions.

Recovery requirements:

- A resumed workflow does not repeat completed work unnecessarily.
- Duplicate tasks are idempotent.
- Failed tasks can be retried within policy.
- Rollback restores the previous known-good commit.
- History is never deleted and protected branches are never force-pushed.

## 7. Human approval center

Approval is required for ambiguous architecture decisions, agent disagreement, unclear model licensing, missing voice consent, security decisions, unreliable tests, public behavior changes, provider account authorization, and unsafe task progression.

Each approval request contains the question, reason, background, choices, recommendation, advantages, disadvantages, consequences, default safe action, and resume action. While waiting, checkpoints are saved, only affected tasks pause, unrelated safe tasks continue, and the dashboard receives the pending state.

## 8. Dashboard

Required views:

1. Overview
2. Agent control
3. Task manager
4. Provider manager
5. Quota monitor
6. Human intervention
7. Project architecture
8. Code activity
9. Test center
10. Security center
11. Deployment center
12. Reports
13. Version history
14. Settings

All values come from actual API or repository state. Completion percentages are calculated from task states and are never fabricated. Zero-billing protections cannot be disabled through ordinary dashboard settings.

## 9. Telugu TTS application

The intended workflow is:

1. The user uploads a short voice reference with documented permission.
2. The audio is validated for format, duration, sample rate, channels, and silence.
3. The user enters Telugu text.
4. A compatible verified model is selected.
5. Speech is generated through an adapter.
6. The user can play, download, and compare output.
7. Temporary files are deleted according to policy.

The initial reference duration target is 3–20 seconds. This is a validation target, not a promise of cloning quality.

A TTS adapter implements reference validation, synthesis, capabilities, and health checks. Only models with verifiable source, compatible licenses, available resources, documented inference requirements, and tested Telugu capability may be enabled.

Evaluation covers pronunciation, naturalness, speaker similarity, intelligibility, artifacts, generation time, memory use, and reference sensitivity. Automatic metrics do not replace human listening evaluation. No percentage improvement is invented.

Voice cloning requires documented speaker authorization. The system provides consent confirmation, temporary processing, deletion, access restrictions, no public audio storage, and synthetic-voice disclosure. Unauthorized impersonation features are prohibited.

## 10. Repository layout

```text
.github/
  workflows/
agents/
config/
orchestrator/
providers/
backend/
frontend/
tts/
audio/
experiments/
tests/
docs/
scripts/
reports/
```

Empty placeholder modules are not allowed. A module appears only when it has real code, tests, or documentation.

## 11. Testing and release gates

Testing levels:

1. Static checks: formatting, linting, type checks where configured, dependency checks, and secret scanning.
2. Unit tests: independent modules.
3. Integration tests: API, scheduler, provider adapters, checkpoints, approvals, and GitHub integration boundaries.
4. End-to-end tests: the actual application workflow.
5. Recovery tests: provider outage, rate limit, interruption, duplicate task, invalid output, failed integration, and interrupted deployment.
6. TTS tests: legally usable audio and Telugu sentences when a verified model is available.

A release requires a successful build, required tests, security checks, no detected secrets, completed license checks, integration checks, and no critical known defect. Skipped tests are reported separately.

## 12. Deployment and rollback

The zero-cost deployment path uses GitHub Actions and self-hosted or event-driven workers. GitHub Pages may host the static frontend only. A Python backend requires a separate persistent host; none is assumed.

Managed Mistral Studio workflows and apps require pay-as-you-go or Enterprise. The current Free plan cannot deploy them. Enabling paid billing is outside this project's approval.

Each release records version, commit SHA, build identifier, test report, dependency snapshot, release notes, and deployment status. Rollback is auditable and restores the previous known-good version.

## 13. Implementation phases

- Phase 0: repository inspection and baseline report.
- Phase 1: foundation, configuration, linting, and test setup.
- Phase 2: orchestrator, scheduler, provider registry, quota manager, state, and checkpoints.
- Phase 3: agent role instructions, dispatch, adapters, structured results, retries, and recovery.
- Phase 4: GitHub workflows, permissions, CI, artifacts, and pull-request integration.
- Phase 5: dashboard and real API connections.
- Phase 6: TTS adapter framework, audio validation, and verified-model integration when available.
- Phase 7: QA, security, recovery tests, and defect fixes.
- Phase 8: zero-cost deployment configuration and documentation.
- Phase 9: final verification and completion report.

## 14. Definition of done

The project is complete only when a user can open the dashboard against a real backend, create and track tasks, dispatch bounded workers, monitor conservative quotas, block paid fallback, retry failures, resume from checkpoints, approve high-risk actions, trace GitHub changes, run automated tests, and execute a verified supported TTS inference workflow when a model is available.

The final report must distinguish implemented, tested, deployed, partially implemented, blocked, and requiring-human-action items. Code generation alone is never completion.
