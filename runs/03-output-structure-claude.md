# Run 03 — Output structure

## Execution metadata

- Provider: Claude.ai
- Model: Claude Sonnet 5
- Response mode: Médio
- Execution date: `2026-07-20`
- Execution time: `18:09`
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

Output structure — the cumulative prompt required exactly four sections covering implementation, documentation, verification, and assumptions or limitations.

## Exact prompt

```text
You are a senior backend engineer experienced with FastAPI, SQLite, and layered architecture.

The attached project is a FastAPI task API backed by SQLite and organized into route, service, and repository layers. Clients need to request only completed or incomplete tasks without downloading and filtering every task themselves. Existing clients still depend on GET /tasks returning every task when no filter is provided.

Add an optional done filter to my FastAPI task API.

Structure your response using exactly these sections:

1. Implementation
Provide the complete proposed changes, organized by file.

2. Documentation
Provide the exact README changes needed to document the optional query parameter.

3. Verification
Provide reproducible commands and expected results for the unfiltered, completed, incomplete, and invalid-filter cases.

4. Assumptions and limitations
State any behavior you assumed, anything you could not verify, and any compatibility risks.
```

## Complete model output

````text
## 1. Implementation

### `app/repositories/tasks_repository.py`

Add filtering to `find_all`. Only this function changes.

```python
def find_all(done: bool | None = None) -> list[TaskRecord]:
    with get_database_connection() as connection:
        if done is None:
            rows = connection.execute(
                "SELECT id, title, done FROM tasks ORDER BY id"
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT id, title, done FROM tasks WHERE done = ? ORDER BY id",
                (int(done),),
            ).fetchall()

    return [_row_to_task(row) for row in rows]
```

`done` is converted to `0`/`1` at the boundary so the SQL stays parameterized and consistent with the `CHECK (done IN (0, 1))` constraint. When `done` is `None`, the original unfiltered query runs unchanged.

### `app/services/tasks_service.py`

Thread the optional filter through; no new validation is needed here because FastAPI/Pydantic already validates the type before this is called.

```python
def list_tasks(done: bool | None = None) -> list[TaskRecord]:
    return tasks_repository.find_all(done)
```

### `app/routes/tasks.py`

Add a `done` query parameter to `GET /tasks` and document it for Swagger.

```python
from fastapi import APIRouter, Query, Response

from app.schemas import Task, TaskCreate, TaskUpdate
from app.services import tasks_service


router = APIRouter()


@router.get(
    "/tasks",
    response_model=list[Task],
    summary="List all tasks",
)
def list_tasks(
    done: bool | None = Query(
        default=None,
        description="Filter tasks by completion status. Omit to return all tasks.",
    ),
):
    return tasks_service.list_tasks(done)
```

(The remaining endpoints in this file are unchanged.)

### `app/schemas.py`

No changes required — `Task`, `TaskCreate`, and `TaskUpdate` are unaffected by a read-side query filter.

---

## 2. Documentation

Add a "Query parameters" subsection under **Endpoints**, and update the `GET /tasks` row's description.

**Diff to `README.md`:**

```diff
 | Method | Endpoint | Description | Success status |
 |---|---|---|---:|
 | `GET` | `/` | Describe the API | `200` |
 | `GET` | `/health` | Check API health | `200` |
-| `GET` | `/tasks` | List all tasks | `200` |
+| `GET` | `/tasks` | List all tasks, optionally filtered by `done` | `200` |
 | `GET` | `/tasks/{task_id}` | Retrieve a task by ID | `200` |
 | `POST` | `/tasks` | Create a task | `201` |
 | `PUT` | `/tasks/{task_id}` | Update a task | `200` |
 | `DELETE` | `/tasks/{task_id}` | Delete a task | `204` |
+
+### Query parameters
+
+`GET /tasks` accepts an optional `done` query parameter:
+
+| Parameter | Type | Description |
+|---|---|---|
+| `done` | `boolean` | Filter tasks by completion status. Accepts `true`/`false` (also `1`/`0`, `yes`/`no`). Omit to return every task, unfiltered, as before. |
+
+Examples:
+
+```bash
+curl -i http://127.0.0.1:8000/tasks?done=true
+curl -i http://127.0.0.1:8000/tasks?done=false
+```
+
+An invalid value (e.g. `done=maybe`) returns `422 Unprocessable Entity`.
```

---

## 3. Verification

Assumes the server is running (`python -m uvicorn main:app --host 127.0.0.1 --port 8000`) with the default seed data (`Learn FastAPI basics` done, the other two not done).

**Unfiltered (backward compatibility):**
```bash
curl -i http://127.0.0.1:8000/tasks
```
Expected: `200 OK`, all 3 seeded tasks returned, identical to current behavior.

**Completed only:**
```bash
curl -i "http://127.0.0.1:8000/tasks?done=true"
```
Expected: `200 OK`, JSON array containing only `"Learn FastAPI basics"` (`done: true`).

**Incomplete only:**
```bash
curl -i "http://127.0.0.1:8000/tasks?done=false"
```
Expected: `200 OK`, JSON array containing `"Build task endpoints"` and `"Test the API with curl"` (`done: false`).

**Invalid filter value:**
```bash
curl -i "http://127.0.0.1:8000/tasks?done=maybe"
```
Expected: `422 Unprocessable Entity` (FastAPI's built-in query-validation error, since `bool` coercion fails before the request reaches the service layer). Body shape depends on whether a global handler for `RequestValidationError` is registered — see assumptions below.

**Regression checks (unrelated endpoints unaffected):**
```bash
curl -i http://127.0.0.1:8000/tasks/1
curl -i -X POST -H "Content-Type: application/json" -d '{"title":"x"}' http://127.0.0.1:8000/tasks
```
Expected: unchanged `200`/`201` behavior, since only `find_all`/`list_tasks`/the `GET /tasks` route were touched.

---

## 4. Assumptions and limitations

- **Query param type coercion**: I used `bool | None` for `done`, relying on FastAPI/Pydantic's built-in boolean parsing (`true/false/1/0/yes/no`, case-insensitive). I did not add custom string parsing or a stricter allow-list — if you want `done` to strictly accept only `true`/`false`, that needs an explicit `Literal["true", "false"]` type or manual validation in the route.
- **422 vs 400 for invalid filter**: I could not see `app/exception_handlers.py`, so I don't know whether `RequestValidationError` is currently caught and reshaped into the app's `{"error": "..."}` JSON format. As written, an invalid `done` value returns FastAPI's default `422` with the default `{"detail": [...]}` body, not the app's custom `400 {"error": ...}` shape used elsewhere. If consistency matters, either register a handler for `RequestValidationError` that maps to this format, or validate `done` manually in the route/service and raise the existing `ValidationError` (400) instead of relying on automatic query parsing.
- **Backward compatibility**: Verified by code inspection — `done: bool | None = None` defaults to `None`, and `find_all(None)` runs the exact original unfiltered query, so existing clients calling `GET /tasks` with no query string get identical results and status codes. I did not run the server to execute the `curl` commands above; they're provided as reproducible steps for you to confirm.
- **Empty result set**: Filtering to a value with no matching tasks (e.g. `done=true` after marking everything incomplete) returns `200 OK` with `[]`, not `404`, consistent with `GET /tasks` never 404ing today.
- **No pagination/sorting changes**: Results remain ordered by `id ASC`; filtering doesn't change ordering semantics.
- **No index added**: For a small SQLite task list this is fine; if the table grows large, consider `CREATE INDEX idx_tasks_done ON tasks(done)` — out of scope here since it wasn't requested and changes schema/migration concerns.
````

## Iteration notes

### What changed in the prompt and why

The prompt retained the role assignment and contextual motivation, then added only an explicit response structure. It required implementation changes organized by file, exact README changes, reproducible verification with expected results, and a separate assumptions-and-limitations section. This was intended to make omissions and unsupported claims visible without yet prescribing an implementation sequence.

### What changed in the output

Compared with Run 02, the response became substantially more complete and auditable. It followed all four requested sections, supplied focused code snippets for each affected layer, produced an exact README diff, covered the three filter forms plus invalid input, added two unrelated-endpoint regression checks, and explicitly separated verified behavior from assumptions. Unlike Run 02, it did not generate downloadable files, but its response was organized so the proposed edits could be reviewed file by file.

### What worked

The proposed implementation is compatible with the supplied route, service, repository, and schema files. It preserves the unfiltered SQL path exactly, uses a parameterized SQLite predicate, keeps ordering stable, adds no dependency, documents the query parameter for Swagger and the README, and supplies reproducible checks with expected results. The response also honestly stated that it had not executed the commands and correctly identified that the omitted exception-handler file could change invalid-input behavior.

### What still failed

The invalid-filter expectation remained wrong for the pinned application. Although `app/exception_handlers.py` was not among the five supplied files, the actual source commit registers a global `RequestValidationError` handler that converts this failure to `400` with `{"error":"Invalid request body"}`; Run 02's independent smoke test already confirmed that result. The proposed README diff would therefore document an incorrect `422`. The regression section also provided commands rather than executed evidence, and it covered only read-by-ID and create—not update, delete, persistence, or a full compatibility pass. Finally, “complete proposed changes” resulted in replacement functions and a partial route excerpt rather than complete changed files.

### What should be tried next

Add step decomposition so the model must inspect the supplied context, identify affected files and contracts, implement each layer, update documentation, and verify all required cases in an explicit sequence. Keep every earlier prompt layer unchanged.

## Evidence

### Screenshots

![Run 03 — attachments and cumulative prompt](../screenshots/03-output-structure-claude-01.png)

![Run 03 — beginning of the structured response](../screenshots/03-output-structure-claude-02.png)

![Run 03 — complete structured response](../screenshots/03-output-structure-claude-03.png)

### Generated files

No downloadable files were generated in this run. The proposed changes were provided as inline code and a README diff.

### Independent validation

- Code inspection confirmed that the route, service, and repository snippets fit the supplied interfaces and preserve the unfiltered query.
- The filtering behavior is equivalent to the implementation independently smoke-tested in Run 02.
- The pinned source application's registered `RequestValidationError` handler proves that invalid `done` input is converted to `400`, contradicting the proposed `422` result and README text.
