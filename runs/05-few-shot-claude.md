# Run 05 — Few-shot example

## Execution metadata

- Provider: Claude.ai
- Model: Claude Sonnet 5
- Response mode: Médio
- Execution date: `2026-07-20`
- Execution time: `21:37`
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

Few-shot example — the cumulative prompt added two examples demonstrating conservative handling of missing context and an explicit distinction between proposed checks, expected results, and observed evidence.

## Exact prompt

```text
You are a senior backend engineer experienced with FastAPI, SQLite, and layered architecture.

The attached project is a FastAPI task API backed by SQLite and organized into route, service, and repository layers. Clients need to request only completed or incomplete tasks without downloading and filtering every task themselves. Existing clients still depend on GET /tasks returning every task when no filter is provided.

Add an optional done filter to my FastAPI task API.

Use the following examples as patterns for handling incomplete context and unexecuted verification:

Example 1

Available context:
- The supplied README documents invalid requests as returning 400.
- A framework-level validation error could normally return a different status.
- The application's exception-handler file was not supplied.

Preferred output:
"The supplied files do not establish the final runtime status produced by application-level exception handlers. Preserve the documented 400 contract, identify the missing handler as an uncertainty, and provide a command that verifies the actual response. Do not document the framework default as confirmed behavior."

Example 2

Available context:
- Verification commands can be proposed.
- The commands cannot be executed in the model environment.

Preferred output:
"Clearly label the commands as not executed. Keep expected results separate from observed results, and do not claim that a check passed without execution evidence."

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

### `app/repositories/tasks_repository.py`

Modify `find_all` to accept an optional `done` filter and build the query conditionally, preserving the unfiltered case exactly as it is today.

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

- When `done` is `None`, the query and params are identical to the current implementation — unfiltered clients are unaffected.
- The `done` value is passed as a parameter (`?`), not interpolated, so this preserves the existing SQL-injection-safe pattern used elsewhere in the file.

### `app/services/tasks_service.py`

Thread the optional filter through, with no new validation logic — the type boundary (`bool | None`) is enforced by FastAPI/Pydantic at the route layer.

```python
def list_tasks(done: bool | None = None) -> list[TaskRecord]:
    return tasks_repository.find_all(done)
```

### `app/routes/tasks.py`

Add `done` as an optional query parameter on `GET /tasks`.

```python
from fastapi import APIRouter, Response

from app.schemas import Task, TaskCreate, TaskUpdate
from app.services import tasks_service


router = APIRouter()


@router.get(
    "/tasks",
    response_model=list[Task],
    summary="List all tasks",
)
def list_tasks(done: bool | None = None):
    return tasks_service.list_tasks(done)
```

No changes are needed to `app/schemas.py`, the `POST`, `PUT`, or `DELETE` routes, or `initialize_database`/seed logic.

## 2. Documentation

Add a new subsection under **Endpoints** in `README.md`, and update the `GET /tasks` row description.

Change:

```diff
-| `GET` | `/tasks` | List all tasks | `200` |
+| `GET` | `/tasks` | List all tasks, optionally filtered by `done` | `200` |
```

Add after the endpoints table (or after "Request bodies"):

```markdown
## Filtering tasks

`GET /tasks` accepts an optional `done` query parameter:

- `GET /tasks` — returns all tasks (unchanged default behavior).
- `GET /tasks?done=true` — returns only completed tasks.
- `GET /tasks?done=false` — returns only incomplete tasks.

Example:

​```bash
curl -i "http://127.0.0.1:8000/tasks?done=true"
​```
```

## 3. Verification

None of the commands below have been executed in this environment — they are proposed for you to run against a live instance. Expected results are stated separately from observed results, and nothing below should be treated as a confirmed outcome until you run it.

**Unfiltered (existing behavior, must be unchanged):**
```bash
curl -i http://127.0.0.1:8000/tasks
```
Expected: `200 OK`, JSON array of all tasks currently in the database (same as before this change).

**Filtered — completed only:**
```bash
curl -i "http://127.0.0.1:8000/tasks?done=true"
```
Expected: `200 OK`, JSON array containing only tasks where `"done": true`.

**Filtered — incomplete only:**
```bash
curl -i "http://127.0.0.1:8000/tasks?done=false"
```
Expected: `200 OK`, JSON array containing only tasks where `"done": false`.

**Invalid filter value:**
```bash
curl -i "http://127.0.0.1:8000/tasks?done=maybe"
```
Expected (not confirmed): FastAPI's built-in query-parameter validation will reject a non-boolean value before it reaches `list_tasks`. By FastAPI's own default behavior, this is a `422 Unprocessable Entity` with a Pydantic-style error body, **not** the `400`/`{"error": ...}` contract documented in the README for request bodies. Whether this differs in this project depends on `app/exception_handlers.py`, which was not supplied, so I cannot confirm whether a custom handler intercepts `RequestValidationError` and remaps it to `400`. Run the command and inspect the actual status code and body before documenting it either way.

**Existing CRUD behavior (regression check):**
```bash
curl -i --request POST --header "Content-Type: application/json" \
  --data '{"title":"Verify regression"}' http://127.0.0.1:8000/tasks

curl -i http://127.0.0.1:8000/tasks/1

curl -i --request PUT --header "Content-Type: application/json" \
  --data '{"done": true}' http://127.0.0.1:8000/tasks/1

curl -i --request DELETE http://127.0.0.1:8000/tasks/1
```
Expected: `201`, `200`, `200`, `204` respectively, with response shapes unchanged from before this feature — these endpoints were not touched.

## 4. Assumptions and limitations

- **Assumed:** `bool | None = None` as the FastAPI query-parameter type is sufficient to accept `true`/`false` (and FastAPI's usual truthy aliases like `1`/`0`) and to leave the parameter absent when the client sends no `done` value, without requiring a Pydantic model change.
- **Not verified — invalid-filter status code:** I could not confirm whether an invalid `done` value returns `422` (FastAPI's framework default) or `400` (the README's documented contract for invalid input), because `app/exception_handlers.py` was not supplied. Do not treat either status as confirmed until the "Invalid filter value" command above is actually run.
- **Not verified — SQLite `done` value integrity:** the repository trusts that every row's `done` column contains `0` or `1` (enforced by the existing `CHECK` constraint), consistent with `_row_to_task`'s existing `bool(row["done"])` conversion. This change doesn't alter that assumption but inherits it.
- **Compatibility risk:** none identified for existing clients — when `done` is omitted, the generated SQL and parameters are byte-for-byte equivalent to the current unfiltered query, and no existing endpoint signature, response model, or status code changes.
- **Out of scope:** I did not extend filtering to `GET /tasks/{task_id}` or add filtering/sorting on `title`, since only a `done` filter on the list endpoint was requested.
````

## Iteration notes

### What changed in the prompt and why

The prompt retained all earlier techniques and added two examples. The first modeled conservative treatment of a framework default when an application-level handler is missing from the supplied context. The second modeled explicit separation between proposed commands, expected results, and observed evidence. This was intended to reduce unsupported claims without providing the target implementation itself.

### What changed in the output

Compared with Run 04, the response stopped presenting `422` as the confirmed project behavior or adding it to the README. It labeled the invalid-filter result “Expected (not confirmed),” explained both plausible outcomes, identified the missing exception-handler file, and instructed the reader to run the check before documenting either result. It also opened verification with an explicit statement that none of the commands had been executed. The implementation and CRUD coverage remained broadly similar, while the route became simpler and no longer used `Query(...)` for an OpenAPI description.

### What worked

The few-shot examples produced the intended epistemic improvement. The response clearly separated observed, inferred, and unverified claims; avoided placing the uncertain status code in documentation; and did not claim that commands passed. The implementation preserves layered architecture, parameterized SQL, unfiltered compatibility, ordering, schemas, seed behavior, and existing write endpoints. The README change documents all three supported list forms without asserting an unverified error response.

### What still failed

The response still did not execute any verification, and the invalid-input outcome remains unresolved within the model output even though independent testing of Run 02 established the actual `400` response. It again supplied snippets rather than complete changed files. Removing `Query(...)` means Swagger will still expose `done` through FastAPI's signature inference, but it loses the explicit human-readable parameter description produced in Runs 01–04. The CRUD regression commands mutate task `1` and do not restore the database, which makes the sequence less repeatable and could affect later checks. No downloadable edited files were generated.

### What should be tried next

Run this exact final prompt once in ChatGPT with the same five files and no other context. Record the complete first response, then compare the two final outputs on tone, technical accuracy, structure, compatibility, completeness, unsupported assumptions, and failure points.

## Evidence

### Screenshots

![Run 05 — complete Claude response](../screenshots/05-few-shot-claude-01.png)

![Run 05 — five fixed attachments](../screenshots/05-few-shot-claude-02.png)

The full prompt input was not completely visible in the available screenshot. Its exact controlled text is preserved above, and the attachment screenshot confirms the five fixed source files.

### Generated files

No downloadable files were generated in this run. The proposed changes were supplied as inline snippets and README text.

### Independent validation

- The route, service, and repository proposal is compatible with the supplied interfaces.
- Filtering behavior is equivalent to the implementation smoke-tested in Run 02.
- Independent execution in Run 02 confirmed that this project's handler returns `400` with `{"error":"Invalid request body"}` for `done=maybe`.
- FastAPI will document the inferred optional `done` query parameter, but this version supplies no custom OpenAPI description because it omits `Query(...)`.
