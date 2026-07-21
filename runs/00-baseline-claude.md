# Run 00 — Naive baseline

## Execution metadata

- Provider: Claude.ai
- Model: Claude Sonnet 5
- Response mode: Médio
- Execution date: `2026-07-20`
- Execution time: `17:31`
- Timezone: `America/Bahia`
- Conversation: Fresh standard chat outside the configured Claude Project
- Source commit: `098dd24f17dc751d88687edc44431ae060c0c7e0`

## Context files supplied

1. `context/source/README.md`
2. `context/source/app/schemas.py`
3. `context/source/app/routes/tasks.py`
4. `context/source/app/services/tasks_service.py`
5. `context/source/app/repositories/tasks_repository.py`

No other files or instructions were supplied.

## Named technique

Naive baseline — no prompt-engineering technique intentionally applied.

## Exact prompt

```text
Add a done filter to my FastAPI task API.
```

## Complete model output

```text
I'll add an optional `done` query parameter to `GET /tasks` so you can filter with `/tasks?done=true` or `/tasks?done=false`, while `/tasks` with no param still returns everything.

Let me update the three layers: route → service → repository.Now the repository layer — add an optional `done` filter to the SQL query:Now the service layer — pass the filter through:Now the route layer — add the query parameter:Now `GET /tasks` accepts an optional `done` query param:

- `GET /tasks` → all tasks (unchanged)
- `GET /tasks?done=true` → only completed tasks
- `GET /tasks?done=false` → only incomplete tasks

FastAPI parses `done` as a bool automatically (accepts `true/false`, `1/0`, etc.) and it's still `None` when omitted, so nothing else changes. The filter is applied in SQL (`WHERE done = ?`) rather than in Python, so it stays consistent with the rest of the repository's parameterized-query style.

One thing worth updating separately if you want: the README's endpoint table and OpenAPI docs don't mention the new param — happy to add a line to the docs if you'd like.
```

## Iteration notes

### What changed in the prompt and why

Nothing was added. This intentionally weak one-line prompt establishes the baseline against which later versions will be compared.

### What changed in the output

Not applicable yet. This is the first output and establishes the initial quality level.

### What worked

The output correctly identified the three affected architectural layers: route, service, and repository. It preserved the existing unfiltered behavior, introduced an optional Boolean query parameter, propagated it through the service layer, and used a parameterized SQL query in the repository without adding dependencies.

### What still failed

The output did not complete the full target task. It omitted the required README update, provided no reproducible curl checks, and did not demonstrate that the filtered and unfiltered cases worked locally or that existing CRUD behavior remained compatible. It also incorrectly suggested that the OpenAPI documentation would not mention the new parameter, although FastAPI automatically documents the typed query parameter. The response asked whether documentation should be updated separately instead of delivering the complete requested feature.

### What should be tried next

Add a role assignment so the model approaches the task as a backend engineer familiar with FastAPI, SQLite, and layered architecture.

## Evidence

### Screenshots

![Run 00 — prompt and beginning of Claude response](../screenshots/00-baseline-claude-prompt.png)

![Run 00 — end of Claude response and model label](../screenshots/00-baseline-claude-response.png)

### Generated files

- [`tasks.py`](../outputs/00-baseline-claude/tasks.py)
- [`tasks_service.py`](../outputs/00-baseline-claude/tasks_service.py)
- [`tasks_repository.py`](../outputs/00-baseline-claude/tasks_repository.py)
