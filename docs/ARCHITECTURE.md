# Architecture

```mermaid
flowchart LR
  User[Human operator] --> Dashboard[React control center]
  Dashboard --> API[FastAPI control plane]
  API --> Engine[Orchestrator engine]
  Engine --> Graph[Task graph and scheduler]
  Engine --> State[SQLite state and checkpoints]
  Engine --> Router[Free-only provider router]
  Router --> OpenRouter[Verified free provider]
  Router --> Groq[Verified free provider]
  Engine --> GitHub[GitHub issues, PRs, Actions, artifacts]
  API --> TTS[TTS service]
  TTS --> Audio[Audio validation and consent]
  TTS --> Adapter[Verified Telugu adapter]
  Adapter --> Output[Generated audio for review]
```

The dashboard is a static frontend. It requires a real API for operational data and actions. GitHub Pages can host only that static frontend; it cannot run the Python backend.

The orchestrator is deterministic. Model-based roles are logical workers dispatched through verified providers. No role can create unlimited agents, and no provider failure can activate a paid route.
