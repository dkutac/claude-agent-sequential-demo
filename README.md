# Claude Agent SDK sequential 3-agent demo

This is a tiny demo project that runs three Claude Agent SDK agents sequentially:

1. **Planner agent** writes a product spec.
2. **Builder agent** reads the spec and creates a small Python CLI app.
3. **Reviewer agent** reviews the app, writes tests, and runs them.

The agents share state through files in `workflow-output/`.

## Prerequisites

- Python 3.10+
- An Anthropic API key

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY
```

Or with `uv`:

```bash
uv sync
cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY
```

## Run

```bash
python sequential_agents.py
```

Expected generated files:

```text
workflow-output/
  spec.md
  app.py
  test_app.py
  review.md
```

## How it works

`sequential_agents.py` calls `query(...)` three times. Each call is a separate agent run with a different system prompt and task. Later agents depend on files produced by earlier agents.

Tools are intentionally limited:

- Planner: `Write`
- Builder: `Read`, `Write`, `Edit`
- Reviewer: `Read`, `Write`, `Edit`, `Bash`

The demo uses `permission_mode="acceptEdits"` so file edits can be approved automatically. Keep the project in a safe sandbox folder when experimenting.
