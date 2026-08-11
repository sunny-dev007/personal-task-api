"""
Sample Personal Task API — intentionally incomplete for WhatsApp agent E2E tests.

WhatsApp test prompts (after selecting this repo):
1. "Add DELETE /tasks/{id} endpoint"
2. "Fix title validation so empty titles are rejected with 400"
3. "Add DELETE /version endpoint"
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator

app = FastAPI(title="Personal Task API", version="0.1.0")

_TASKS: dict[int, dict] = {}
_NEXT_ID = 1

# Mock user state: None means deleted
_mock_user: UserResponse | None = UserResponse(id=1, name="John Doe", email="john.doe@example.com")


class TaskCreate(BaseModel):
    title: str = Field(..., description="Task title")
    done: bool = False

    @validator('title')
    def title_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Title must not be empty')
        return v


class Task(TaskCreate):
    id: int


class MockDataResponse(BaseModel):
    id: int = Field(..., description="Mock ID")
    name: str = Field(..., description="Mock name")
    status: str = Field(..., description="Mock status")


class UserResponse(BaseModel):
    id: int = Field(..., description="User ID")
    name: str = Field(..., description="User name")
    email: str = Field(..., description="User email")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task])
def list_tasks() -> list[Task]:
    return [Task(**t) for t in _TASKS.values()]


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(payload: TaskCreate) -> Task:
    global _NEXT_ID
    task = {"id": _NEXT_ID, "title": payload.title, "done": payload.done}
    _TASKS[_NEXT_ID] = task
    _NEXT_ID += 1
    return Task(**task)


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    task = _TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return Task(**task)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    if task_id not in _TASKS:
        raise HTTPException(status_code=404, detail="Task not found")
    del _TASKS[task_id]
    return None


@app.get("/version")
def get_version() -> dict[str, str]:
    return {"version": app.version}


@app.get("/testing")
def testing() -> dict[str, str]:
    return {"message": "Testing endpoint is working"}


@app.put("/testing", response_model=MockDataResponse, status_code=200)
def put_testing() -> MockDataResponse:
    mock_data = MockDataResponse(id=123, name="Mock User", status="active")
    return mock_data


@app.get("/user", response_model=UserResponse)
def get_user() -> UserResponse:
    if _mock_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return _mock_user


@app.delete("/user", status_code=204, responses={404: {"description": "User not found"}})
def delete_user() -> None:
    """
    Delete the mock user resource.

    Returns 204 No Content on successful deletion.
    Returns 404 Not Found if the user does not exist.

    Note: This is a mock endpoint with ephemeral state.
    """
    global _mock_user
    if _mock_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    _mock_user = None
    return None
