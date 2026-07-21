# Run 04 — Step decomposition

## Execution metadata

- Provider: Claude.ai
- Model: Claude Sonnet 5
- Response mode: Médio
- Execution date: `2026-07-20`
- Execution time: `18:19`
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

Step decomposition — the cumulative prompt added a six-stage workflow for inspecting the context, tracing the layers, implementing the minimum change, documenting it, verifying behavior, and reviewing risks.

## Exact prompt

```text
You are a senior backend engineer experienced with FastAPI, SQLite, and layered architecture.

The attached project is a FastAPI task API backed by SQLite and organized into route, service, and repository layers. Clients need to request only completed or incomplete tasks without downloading and filtering every task themselves. Existing clients still depend on GET /tasks returning every task when no filter is provided.

Add an optional done filter to my FastAPI task API.

Complete the task in this sequence:

1. Inspect the supplied files and identify the existing API contract and the files affected by the feature.
2. Trace the filter through the route, service, and repository layers.
3. Prepare the minimum implementation changes while preserving unfiltered behavior.
4. Prepare the README changes for the new query parameter.
5. Prepare verification commands and expected results for filtered, unfiltered, invalid-input, and existing CRUD behavior.
6. Review the proposal for compatibility risks and unsupported assumptions.

Structure your response using exactly these sections:

1. Implementation
Provide the complete proposed changes, organized by file.

2. Documentation
Provide the exact README changes needed to document the optional query parameter.

3. Verification
Provide reproducible commands and expected results for the unfiltered, completed, incomplete, invalid-filter, and existing CRUD cases.

4. Assumptions and limitations
State any behavior you assumed, anything you could not verify, and any compatibility risks.
```

## Complete model output

````text
## 1. Implementation

**`app/repositories/tasks_repository.py`** — extend `find_all` to accept an optional filter and build the query conditionally, so the unfiltered path is untouched.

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

**`app/services/tasks_service.py`** — pass the filter through untouched; no new business rule is needed since `bool | None` is already a valid, unambiguous type.

```python
def list_tasks(done: bool | None = None) -> list[TaskRecord]:
    return tasks_repository.find_all(done)
```

**`app/routes/tasks.py`** — add the optional `done` query parameter, documented for Swagger.

```python
from fastapi import APIRouter, Query, Response

...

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

No changes are needed to `app/schemas.py` — `Task` already models `done: bool`, and the query parameter is independent of the request/response body schemas.

## 2. Documentation

In the **Endpoints** table, update the `GET /tasks` row's description:

```diff
-| `GET` | `/tasks` | List all tasks | `200` |
+| `GET` | `/tasks` | List all tasks, optionally filtered by `done` | `200` |
```

Add a new subsection after **Endpoints** (or under **Request bodies**):

```markdown
## Query parameters

`GET /tasks` accepts an optional `done` query parameter to filter results by
completion status.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `done` | `boolean` | No | If omitted, all tasks are returned. If `true`, only completed tasks are returned. If `false`, only incomplete tasks are returned. |

Examples:

```bash
curl -i "http://127.0.0.1:8000/tasks"              # all tasks
curl -i "http://127.0.0.1:8000/tasks?done=true"     # completed only
curl -i "http://127.0.0.1:8000/tasks?done=false"    # incomplete only
```

An invalid value (e.g. `done=maybe`) returns `422 Unprocessable Entity` with a
FastAPI validation error body.
```

## 3. Verification

Assuming the default seed data (`done=1, 0, 0`) and the server running locally:

**Unfiltered (existing behavior, must be unchanged):**
```bash
curl -i "http://127.0.0.1:8000/tasks"
```
Expected: `200 OK`, JSON array of all 3 seed tasks (or all tasks currently in the DB).

**Completed only:**
```bash
curl -i "http://127.0.0.1:8000/tasks?done=true"
```
Expected: `200 OK`, array containing only `"Learn FastAPI basics"` (`done: true`).

**Incomplete only:**
```bash
curl -i "http://127.0.0.1:8000/tasks?done=false"
```
Expected: `200 OK`, array containing `"Build task endpoints"` and `"Test the API with curl"` (`done: false`).

**Invalid filter value:**
```bash
curl -i "http://127.0.0.1:8000/tasks?done=maybe"
```
Expected: `422 Unprocessable Entity` from FastAPI's built-in query validation (handled automatically since `done` is typed `bool | None`; no custom error-handling code needed).

**Existing CRUD regression check** (confirms other endpoints/layers are untouched):
```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"title":"Buy milk"}' http://127.0.0.1:8000/tasks
curl -i http://127.0.0.1:8000/tasks/1
curl -i -X PUT -H "Content-Type: application/json" -d '{"done": true}' http://127.0.0.1:8000/tasks/2
curl -i -X DELETE http://127.0.0.1:8000/tasks/3
curl -i http://127.0.0.1:8000/tasks/999
```
Expected: `201`, `200`, `200`, `204`, `404` respectively — same as before this change, since `create`, `get`, `update`, and `remove` in the repository/service/route layers were not modified.

## 4. Assumptions and limitations

- **Boolean coercion**: FastAPI/Pydantic will accept common truthy/falsy string forms (`true`, `false`, `1`, `0`) for a `bool` query parameter. I did not verify the exact accepted set against the installed FastAPI/Pydantic versions in this environment — worth a quick manual check with `?done=1` and `?done=0` if the client library expects those specifically.
- **`done` omitted vs. `done` empty string**: I assumed `?done=` (empty value) should be treated as invalid input (422) rather than "no filter," consistent with default FastAPI query parsing. This wasn't explicitly specified and could surprise clients that expect empty string to mean "no filter."
- **No change to response schema or status codes**: The feature is additive only — `Task`, `TaskCreate`, `TaskUpdate`, POST/PUT/DELETE behavior, and error handling in `app/errors.py`/`app/exception_handlers.py` are unaffected. I could not inspect those two files (not supplied), so I'm assuming they don't intercept query-parameter validation errors in a way that would change the 422 response shape.
- **SQL injection safety**: The new query still uses parameterized placeholders (`?`), consistent with the existing repository pattern, so no new injection surface is introduced.
- **Performance**: No index exists on the `done` column. For the current scale (a small local SQLite seed dataset) this is irrelevant, but if the dataset were expected to grow significantly, an index (`CREATE INDEX idx_tasks_done ON tasks(done)`) would be a reasonable follow-up — I did not add one since it's out of scope for "minimum implementation changes."
- **Testing**: I could not actually run the server or curl commands in this environment (no test suite was supplied), so the "Expected" results above are derived from tracing the code logic, not from an executed test run.
````

## Iteration notes

### What changed in the prompt and why

The prompt retained the role, context, motivation, and four-section output structure, then added only a six-stage task decomposition. The stages required inspection of the supplied contract, tracing through the layers, minimum implementation, README work, verification, and a final risk review. This was intended to increase completeness and compatibility checking without adding an example solution.

### What changed in the output

Compared with Run 03, the implementation remained essentially the same, but verification coverage improved materially. The response expanded the regression checks from two endpoints to a full CRUD-oriented sequence covering create, read, update, delete, and not-found behavior. It also made the unchanged schema explicit and more directly tied each implementation edit to the corresponding layer. The response continued to use the required four-section format and remained concise.

### What worked

The proposed filter remains technically sound: it preserves the exact unfiltered SQL path, uses a parameterized predicate, passes the optional Boolean cleanly through route, service, and repository, keeps ordering stable, and requires no new dependency or schema change. Documentation and expected results are concrete. The broader CRUD verification plan is a clear improvement over Run 03 and directly addresses compatibility beyond the new read filter.

### What still failed

The response again documented and expected `422` for invalid or empty `done` input. In the pinned application, the registered `RequestValidationError` handler converts both cases to `400` with `{"error":"Invalid request body"}`. Claude correctly disclosed that the exception-handler file was not supplied, but it still promoted the unverified `422` assumption into the README and expected results instead of aligning with the supplied README's existing `400` contract or qualifying the documentation change. The commands were not executed, so their results remain predictions. The generated implementation was provided as snippets rather than complete changed files, despite that explicit output requirement.

### What should be tried next

Add a few-shot example that demonstrates how to handle a missing context file conservatively: distinguish observed facts from assumptions, preserve the documented error contract, and mark uncertain behavior for verification rather than asserting it. Keep every earlier technique and prompt component unchanged.

## Evidence

### Screenshots

![Run 04 — cumulative prompt](../screenshots/04-step-decomposition-claude-01.png)

![Run 04 — five fixed attachments](../screenshots/04-step-decomposition-claude-02.png)

![Run 04 — complete response](../screenshots/04-step-decomposition-claude-03.png)

### Generated files

No downloadable files were generated in this run. The proposed changes were supplied as inline snippets and README text.

### Independent validation

- Code inspection confirms that the proposed route, service, and repository changes fit the supplied interfaces.
- The implementation behavior is equivalent to the filtering logic independently smoke-tested in Run 02.
- The pinned source handler and Run 02 execution confirm `400`, not `422`, for invalid Boolean input.
- The supplied README already establishes `400 Bad Request` for invalid request input, so the proposed `422` documentation conflicts with the visible context as well as the omitted runtime handler.
