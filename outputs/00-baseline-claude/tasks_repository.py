import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parents[2] / "tasks.db"

SEED_TASKS = (
    ("Learn FastAPI basics", 1),
    ("Build task endpoints", 0),
    ("Test the API with curl", 0),
)

TaskRecord = dict[str, bool | int | str]


@contextmanager
def get_database_connection() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    with get_database_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
            )
            """
        )

        task_count = connection.execute(
            "SELECT COUNT(*) FROM tasks"
        ).fetchone()[0]

        if task_count == 0:
            connection.executemany(
                "INSERT INTO tasks (title, done) VALUES (?, ?)",
                SEED_TASKS,
            )


def _row_to_task(row: sqlite3.Row) -> TaskRecord:
    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"]),
    }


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


def find_by_id(task_id: int) -> TaskRecord | None:
    with get_database_connection() as connection:
        row = connection.execute(
            "SELECT id, title, done FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    return _row_to_task(row) if row is not None else None


def create(title: str) -> TaskRecord:
    with get_database_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            (title, 0),
        )

        task_id = cursor.lastrowid

        if task_id is None:
            raise RuntimeError("SQLite did not return the new task ID")

    return {
        "id": task_id,
        "title": title,
        "done": False,
    }


def update(
    task_id: int,
    title: str | None,
    done: bool | None,
) -> TaskRecord | None:
    done_value = int(done) if done is not None else None

    with get_database_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET
                title = COALESCE(?, title),
                done = COALESCE(?, done)
            WHERE id = ?
            """,
            (title, done_value, task_id),
        )

        if cursor.rowcount == 0:
            return None

        row = connection.execute(
            "SELECT id, title, done FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

        if row is None:
            raise RuntimeError("Updated task could not be read from SQLite")

    return _row_to_task(row)


def remove(task_id: int) -> bool:
    with get_database_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,),
        )

        deleted = cursor.rowcount > 0

    return deleted
