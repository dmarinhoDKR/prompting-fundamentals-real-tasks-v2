from app.errors import NotFoundError, ValidationError
from app.repositories import tasks_repository
from app.repositories.tasks_repository import TaskRecord


def list_tasks(done: bool | None = None) -> list[TaskRecord]:
    return tasks_repository.find_all(done)


def get_task(task_id: int) -> TaskRecord:
    task = tasks_repository.find_by_id(task_id)

    if task is None:
        raise NotFoundError(f"Task {task_id} not found")

    return task


def create_task(title: str) -> TaskRecord:
    normalized_title = title.strip()

    if not normalized_title:
        raise ValidationError("Title is required")

    return tasks_repository.create(normalized_title)


def update_task(
    task_id: int,
    title: str | None,
    done: bool | None,
) -> TaskRecord:
    if title is None and done is None:
        raise ValidationError("Invalid request body")

    normalized_title = None

    if title is not None:
        normalized_title = title.strip()

        if not normalized_title:
            raise ValidationError("Title is required")

    task = tasks_repository.update(
        task_id,
        normalized_title,
        done,
    )

    if task is None:
        raise NotFoundError(f"Task {task_id} not found")

    return task


def delete_task(task_id: int) -> None:
    if not tasks_repository.remove(task_id):
        raise NotFoundError(f"Task {task_id} not found")
