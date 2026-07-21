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


@router.get(
    "/tasks/{task_id}",
    response_model=Task,
    summary="Get a task by ID",
    responses={
        404: {
            "description": "Task not found",
        },
    },
)
def get_task(task_id: int):
    return tasks_service.get_task(task_id)


@router.post(
    "/tasks",
    response_model=Task,
    status_code=201,
    summary="Create a task",
    responses={
        400: {
            "description": "Invalid task title",
        },
    },
)
def create_task(task_data: TaskCreate):
    return tasks_service.create_task(task_data.title)


@router.put(
    "/tasks/{task_id}",
    response_model=Task,
    summary="Update a task",
    responses={
        400: {
            "description": "Invalid update body",
        },
        404: {
            "description": "Task not found",
        },
    },
)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
):
    return tasks_service.update_task(
        task_id,
        task_data.title,
        task_data.done,
    )


@router.delete(
    "/tasks/{task_id}",
    status_code=204,
    summary="Delete a task",
    responses={
        404: {
            "description": "Task not found",
        },
    },
)
def delete_task(task_id: int):
    tasks_service.delete_task(task_id)
    return Response(status_code=204)
