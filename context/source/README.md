# Task API

A persistent CRUD API for managing tasks, built with Python, FastAPI, and SQLite.

The project demonstrates request validation, RESTful endpoints, layered
architecture, persistent storage, appropriate HTTP status codes, JSON error
responses, and interactive OpenAPI documentation through Swagger UI.

## Features

- List all tasks
- Retrieve a task by ID
- Create a task
- Update a task
- Delete a task
- Validate missing, empty, or invalid request bodies
- Return JSON errors for invalid requests and unknown task IDs
- Persist tasks in SQLite across server restarts
- Create and seed the database automatically
- Organize the application into routes, services, and repositories
- Inspect and modify data directly with SQL
- Explore and execute every endpoint through Swagger UI

## Tech stack

- Python 3.11+
- FastAPI 0.139.0
- Uvicorn 0.51.0
- Pydantic 2
- SQLite 3 through Python's standard-library `sqlite3` module

## Architecture

The API follows a layered architecture:

```text
HTTP request
    ↓
Routes
    ↓
Services
    ↓
Repository
    ↓
SQLite
```

- `app/routes/`: HTTP endpoints, request handling, and response codes
- `app/services/`: business rules and application behavior
- `app/repositories/`: parameterized SQLite queries and persistence
- `app/schemas.py`: Pydantic request and response models
- `app/errors.py`: application-specific errors
- `app/exception_handlers.py`: consistent JSON error responses
- `app/main.py`: application initialization and router registration
- `main.py`: compatibility entry point for Uvicorn

The HTTP routes and response contract remained unchanged when the in-memory
storage was replaced with SQLite.

## Storage

Tasks are stored in a local SQLite database named `tasks.db`.

The application creates the database and the `tasks` table automatically when
it starts. Three example tasks are inserted only when the table is empty. Data
created, updated, or deleted through the API persists across server restarts.

The database file is gitignored because it is a local runtime artifact that can
be recreated automatically.

## Database schema

The database is initialized with this table:

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
);
```

Database connections are managed with commit, rollback, and close behavior.
Application values are passed to SQL statements using placeholders rather than
string interpolation.

## Quick start

Clone the repository:

```bash
git clone https://github.com/dmarinhoDKR/crud-api-assignment.git
cd crud-api-assignment
```

Create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the API:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

On the first startup, the application creates `tasks.db`, creates the table, and
inserts the seed tasks. The API is then available at:

```text
http://127.0.0.1:8000
```

Swagger UI is available at:

```text
http://127.0.0.1:8000/docs
```

## Endpoints

| Method | Endpoint | Description | Success status |
|---|---|---|---:|
| `GET` | `/` | Describe the API | `200` |
| `GET` | `/health` | Check API health | `200` |
| `GET` | `/tasks` | List all tasks | `200` |
| `GET` | `/tasks/{task_id}` | Retrieve a task by ID | `200` |
| `POST` | `/tasks` | Create a task | `201` |
| `PUT` | `/tasks/{task_id}` | Update a task | `200` |
| `DELETE` | `/tasks/{task_id}` | Delete a task | `204` |

## Request bodies

Create a task:

```json
{
  "title": "Buy milk"
}
```

Update a task using either field or both:

```json
{
  "title": "Buy groceries",
  "done": true
}
```

## HTTP status codes

| Status | Meaning |
|---:|---|
| `200 OK` | Successful read or update |
| `201 Created` | Task created |
| `204 No Content` | Task deleted |
| `400 Bad Request` | Missing, empty, or invalid request body |
| `404 Not Found` | Task ID does not exist |

Errors are returned as JSON:

```json
{
  "error": "Task 99 not found"
}
```

## Example with `curl -i`

Request:

```bash
curl -i \
  --request POST \
  --header "Content-Type: application/json" \
  --data '{"title":"Buy milk"}' \
  http://127.0.0.1:8000/tasks
```

Response:

```text
HTTP/1.1 201 Created
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

## Inspect the database

Query the database with Python's SQLite shell:

```bash
python -m sqlite3 tasks.db \
  "SELECT id, title, done FROM tasks ORDER BY id;"
```

The database can also be opened graphically:

```bash
sqlitebrowser tasks.db
```

The complete manual SQL experiment, including `SELECT`, `UPDATE`, and `DELETE`
statements, is documented in
[docs/sql-exploration.md](docs/sql-exploration.md).

## Persistence verification

Persistence was verified by creating and updating tasks through the API,
restarting the server, and confirming that the data remained available. Direct
SQL updates and deletions were also immediately reflected by `GET /tasks`.

## SQLite evidence

Tasks stored in SQLite:

![Tasks stored in SQLite](docs/sqlite-tasks-data.png)

Database structure:

![SQLite tasks table structure](docs/sqlite-tasks-schema.png)

## Swagger UI

Every endpoint can be executed through Swagger UI at `/docs`.

![Task API Swagger UI](docs/swagger-ui.jpeg)
