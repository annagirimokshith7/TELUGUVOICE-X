# API

Interactive documentation is available at `/docs` when the FastAPI app is running.

## Control plane

- `GET /api/health`
- `GET /api/overview`
- `GET /api/tasks`
- `POST /api/tasks`
- `GET /api/tasks/{task_id}`
- `POST /api/tasks/{task_id}/retry`
- `POST /api/tasks/{task_id}/cancel`
- `GET /api/agents`
- `GET /api/providers`
- `GET /api/approvals`
- `GET /api/approvals/history`
- `POST /api/approvals/{approval_id}/decision`
- `GET /api/settings`
- `PUT /api/settings`

## Operations

- `GET /api/architecture`
- `GET /api/security`
- `GET /api/tests`
- `GET /api/deployment`
- `GET /api/reports`
- `GET /api/activity`
- `GET /api/versions`
- `GET /api/workflows`
- `GET /api/downloads`

## TTS

- `POST /api/tts/text/validate`
- `GET /api/tts/adapters`
- `POST /api/tts/synthesize`

Synthesis requires multipart fields `audio`, `adapter_name`, `text`, and `consent`. It returns `503` until a verified adapter is registered.
