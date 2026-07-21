# Run 01 — Role assignment

## Execution metadata

- Provider: Claude.ai
- Model: Claude Sonnet 5
- Response mode: Médio
- Execution date: `2026-07-20`
- Execution time: `17:50`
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

Role assignment — the model was instructed to act as a senior backend engineer experienced with the technologies and architecture present in the supplied source files.

## Exact prompt

```text
You are a senior backend engineer experienced with FastAPI, SQLite, and layered architecture.

Add a done filter to my FastAPI task API.
```

## Complete model output

````text
Here's how to add an optional `done` query filter (`GET /tasks?done=true`) while keeping the layered architecture intact.

## 1. Repository — filter at the SQL level

```python
def find_all(done: bool | None = None) -> list[TaskRecord]:
    query = "SELECT id, title, done FROM tasks"
    params: tuple = ()

    if done is not None:
        query += " WHERE done = ?"
        params = (int(done),)

    query += " ORDER BY id"

    with get_database_connection() as connection:
        rows = connection.execute(query, params).fetchall()

    return [_row_to_task(row) for row in rows]
```

Filtering in SQL (rather than fetching everything and filtering in Python) keeps it efficient and consistent with how the rest of the repository already uses parameterized queries.

## 2. Service — pass the filter through

```python
def list_tasks(done: bool | None = None) -> list[TaskRecord]:
    return tasks_repository.find_all(done)
```

No validation needed here since FastAPI/Pydantic will already coerce the query param to a proper `bool` or `None`.

## 3. Route — accept it as a query parameter

```python
from fastapi import APIRouter, Query, Response

@router.get(
    "/tasks",
    response_model=list[Task],
    summary="List all tasks",
)
def list_tasks(
    done: bool | None = Query(
        default=None,
        description="Filter tasks by completion status",
    ),
):
    return tasks_service.list_tasks(done)
```

## Behavior

| Request | Result |
|---|---|
| `GET /tasks` | all tasks |
| `GET /tasks?done=true` | only completed tasks |
| `GET /tasks?done=false` | only incomplete tasks |

FastAPI accepts `true/false`, `1/0`, `yes/no` for a `bool` query param, and it'll show up correctly in Swagger UI at `/docs` as an optional dropdown/boolean field.

One thing worth deciding: if someone passes an invalid value like `?done=maybe`, FastAPI will return its default `422 Unprocessable Entity` (not your custom `400` JSON error format), since that validation happens before your service layer runs. If you want that to match your existing `400` error contract, you'd need a custom exception handler for `RequestValidationError` in `app/exception_handlers.py` — let me know if you want that too.
````

## Iteration notes

### What changed in the prompt and why

The prompt added only a role assignment: a senior backend engineer experienced with FastAPI, SQLite, and layered architecture. The goal was to see whether role-specific framing would improve architectural awareness and implementation quality without adding task requirements or an output format.

### What changed in the output

Compared with Run 00, the response became more structured and explanatory. It presented separate repository, service, and route sections, added an explicit FastAPI `Query` declaration and description, included a behavior table, and correctly explained that the query parameter would appear automatically in Swagger UI. It also identified a possible validation-status concern. However, it stopped at isolated snippets instead of producing the complete edited files supplied by the baseline, so it became less directly applicable despite being clearer.

### What worked

The output preserved the layered architecture and unfiltered behavior, propagated the optional Boolean through all three layers, filtered in SQLite, and kept the filter value parameterized. It added no runtime dependency. The explicit `Query` declaration improved generated API documentation, and the behavior table made the three expected request forms easy to inspect.

### What still failed

The output still did not complete the target task: it omitted the README update, reproducible `curl` checks, local execution evidence, and compatibility checks for the existing CRUD operations. It supplied snippets rather than complete files. Its statement that invalid Boolean input would necessarily return the default `422` was not verified from the supplied files and does not match the source application at the pinned commit, which registers a `RequestValidationError` handler that returns `400`. It also referenced `app/exception_handlers.py`, a file that was not among the supplied context files, instead of clearly marking that behavior as unknown from the available context.

### What should be tried next

Add context and motivation describing the existing API, the compatibility goal, and why the filter must preserve the current architecture and behavior. Keep the role assignment and all other aspects unchanged.

## Evidence

### Screenshots

![Run 01 — attachments, exact prompt, and response opening](../screenshots/01-role-assignment-claude-01.png)

![Run 01 — repository and service snippets](../screenshots/01-role-assignment-claude-02.png)

![Run 01 — route snippet and behavior table](../screenshots/01-role-assignment-claude-03.png)

![Run 01 — validation discussion and model label](../screenshots/01-role-assignment-claude-04.png)

### Generated files

No files were generated for download in this run. The model returned inline code snippets only.
