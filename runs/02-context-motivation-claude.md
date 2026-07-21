# Run 02 — Context and motivation

## Execution metadata

- Provider: Claude.ai
- Model: Claude Sonnet 5
- Response mode: Médio
- Execution date: `2026-07-20`
- Execution time: `18:00`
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

Context and motivation — the cumulative prompt explained the existing storage and architectural design, the client need behind the filter, and the importance of preserving unfiltered behavior.

## Exact prompt

```text
You are a senior backend engineer experienced with FastAPI, SQLite, and layered architecture.

The attached project is a FastAPI task API backed by SQLite and organized into route, service, and repository layers. Clients need to request only completed or incomplete tasks without downloading and filtering every task themselves. Existing clients still depend on GET /tasks returning every task when no filter is provided.

Add an optional done filter to my FastAPI task API.
```

## Complete model output

````text
The filter threads through all three layers, `done` defaulting to `None` at each level so `GET /tasks` with no query string behaves exactly as before:

- **Route** (`tasks.py`): added a `done: bool | None` query parameter via `Query(...)`, with a description for the OpenAPI docs. `GET /tasks?done=true` and `GET /tasks?done=false` now work; `GET /tasks` still returns everything.
- **Service** (`tasks_service.py`): `list_tasks` just forwards `done` to the repository — no business logic needed here.
- **Repository** (`tasks_repository.py`): `find_all` builds the SQL conditionally — appends `WHERE done = ?` only when a filter is given, still using a parameterized query (no string interpolation of the value itself).

Quick test once running:

```bash
curl -i "http://127.0.0.1:8000/tasks?done=true"
curl -i "http://127.0.0.1:8000/tasks?done=false"
curl -i "http://127.0.0.1:8000/tasks"
```

FastAPI will reject non-boolean values for `done` automatically with a `422`, since it's typed as `bool | None`.
````

## Iteration notes

### What changed in the prompt and why

The prompt retained the role assignment and added only context and motivation: the existing FastAPI, SQLite, and layered design; the client need for server-side filtering; and the compatibility reason for preserving unfiltered `GET /tasks`. This was intended to make the desired behavior and architectural constraints meaningful without yet prescribing an output format or implementation steps.

### What changed in the output

Compared with Run 01, the response became shorter and more implementation-oriented. It emphasized `None` as the compatibility mechanism, generated complete edited files for all three affected layers, and added reproducible `curl` commands for the three required request forms. It retained an explicit `Query` description for OpenAPI. This restored the directly usable file outputs that Run 01 had lost while keeping the clearer architectural framing introduced by the role assignment.

### What worked

The generated implementation preserved the layered architecture, performed filtering in SQLite with a parameterized value, added no dependency, documented the query parameter in OpenAPI, and preserved the unfiltered response. Independent smoke testing in a temporary copy of the pinned source project confirmed that all three generated files compile and that `/tasks`, `/tasks?done=true`, and `/tasks?done=false` return the expected task sets. The generated OpenAPI schema also contained the optional Boolean `done` parameter and its description.

### What still failed

The response still omitted the required README update and did not execute the suggested `curl` commands or show their results. It did not test the remaining CRUD operations for regressions. Its final statement that invalid Boolean input would return `422` was incorrect for the pinned source application: independent execution of `GET /tasks?done=maybe` returned the project's custom `400` JSON response, `{"error":"Invalid request body"}`. Thus, the generated feature worked, but the response still fell short of the target task's documentation and verification criteria.

### What should be tried next

Add a specified output structure so the response must separate implementation changes, documentation, verification commands, and known limitations. Keep the role assignment, context, motivation, and task unchanged.

## Evidence

### Screenshots

![Run 02 — attachments, cumulative prompt, and implementation summary](../screenshots/02-context-motivation-claude-01.png)

![Run 02 — curl checks, validation claim, and generated files](../screenshots/02-context-motivation-claude-02.png)

### Generated files

- [`tasks.py`](../outputs/02-context-motivation-claude/tasks.py)
- [`tasks_service.py`](../outputs/02-context-motivation-claude/tasks_service.py)
- [`tasks_repository.py`](../outputs/02-context-motivation-claude/tasks_repository.py)

### Independent validation

The generated files were tested in a temporary copy of the pinned source project. The source repository and fixed context snapshot were not modified.

- Python compilation: passed
- `GET /tasks`: returned all three seed tasks
- `GET /tasks?done=true`: returned the completed seed task
- `GET /tasks?done=false`: returned the two incomplete seed tasks
- `GET /tasks?done=maybe`: returned `400` with `{"error":"Invalid request body"}`
- OpenAPI: included an optional Boolean `done` query parameter with the generated description
