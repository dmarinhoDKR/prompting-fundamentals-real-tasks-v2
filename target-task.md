# Target Task

## FL-01 source

Selected target task: **Build and test small backend API features**.

Original success definition:

> A feature is done when the endpoint runs locally, returns the expected JSON, is documented in the README, and has been tested through browser or curl.

## Concrete task

Add optional filtering by completion status to the existing `GET /tasks` endpoint of the FastAPI and SQLite Task API.

## Fixed source context

- Source repository: https://github.com/dmarinhoDKR/crud-api-assignment
- Source commit: `098dd24f17dc751d88687edc44431ae060c0c7e0`
- Architecture: routes, services, repositories, schemas, and SQLite
- Context files: `context/source/`

The source snapshot must remain unchanged throughout the prompt experiment.

## Current behavior

`GET /tasks` returns every task ordered by ID.

## Intended behavior

- `GET /tasks` returns every task.
- `GET /tasks?done=true` returns only completed tasks.
- `GET /tasks?done=false` returns only pending tasks.
- Existing response schemas, routes, and status codes remain compatible.

## Ground-truth constraints

These constraints are used to evaluate the outputs. They are not automatically included in every prompt version.

- Preserve the layered architecture.
- Use parameterized SQL.
- Avoid new runtime dependencies.
- Preserve existing CRUD behavior.
- Document the new query parameter in the README.
- Provide reproducible `curl` checks.

## Evaluation dimensions

Each output will be evaluated for:

1. Technical correctness
2. Compatibility with the existing code
3. Respect for the project architecture
4. Scope control
5. Testability
6. Clarity
7. Unsupported assumptions

## Completion criteria

The real task is complete when:

- the optional filter works locally;
- the endpoint returns the expected JSON;
- existing behavior remains compatible;
- the README documents the filter;
- both filtered cases and the unfiltered case are tested with `curl`.
