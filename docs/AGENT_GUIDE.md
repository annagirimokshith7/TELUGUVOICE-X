# Agent guide

Read [PROJECT_BOOK.md](PROJECT_BOOK.md) and `agents/shared.md` before accepting a task.

## Task submission

Create a GitHub issue using the autonomous task template or call `POST /api/tasks` with a task ID, role, objective, dependencies, allowed paths, deliverables, acceptance criteria, and test requirements.

## Execution

- Initial concurrency is two workers.
- Independent tasks may run concurrently.
- Tasks sharing paths are serialized by dependency ownership.
- Every result uses the structured task-result schema.
- Completion requires actual files, tests, and acceptance evidence.
- High-risk decisions pause in the approval center.

## Roles

Role instruction files are in `agents/`. The reviewer role is read-only. The security role can block release. The TTS role cannot enable a model without license and Telugu-capability evidence.

## Recovery

Checkpoints record completed, pending, and failed tasks. Retry only incomplete work. Do not repeat completed tasks unnecessarily.
