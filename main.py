from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from database import cursor, conn
app = FastAPI()

class TaskCreate(BaseModel):
    text: str = Field(min_length=1, max_length=100)
class TaskEdit(BaseModel):
    text: str = Field(min_length=1, max_length=100)
class Task(BaseModel):
    id: int
    text: str
    done: bool
@app.get("/")
def root():
    return {"message": "Working"}
@app.post("/tasks", response_model=Task)
def add_task(task: TaskCreate):
    cursor.execute(
        "INSERT INTO tasks (text, done) VALUES (?, ?)",
        (task.text, False)
    )
    conn.commit()
    new_task = {
        "id": cursor.lastrowid,
        "text": task.text,
        "done": False
    }
    return new_task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    cursor.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    cursor.execute("DElETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    return {"message": "Task deleted"}
@app.put("/tasks/{task_id}/done")
def done_task(task_id: int):
    cursor.execute("SELECT done FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if bool(task[0]):
        raise HTTPException(status_code=400, detail="Task already done")
    cursor.execute("UPDATE tasks SET done = ? WHERE id = ?", (True, task_id))
    conn.commit()
    return {"message": "Task done"}
@app.put("/tasks/{task_id}")
def edit_task(task_id: int, new_text: TaskEdit):
    cursor.execute("SELECT done FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if bool(task[0]):
        raise HTTPException(status_code=400, detail="Task already done")
    cursor.execute("UPDATE tasks SET text = ? WHERE id = ?", (new_text.text, task_id))
    conn.commit()
    return {"message": "Task edited"}
@app.get("/tasks", response_model=list[Task])
def get_tasks(done: bool = None):
    cursor.execute("SELECT id, text, done FROM tasks")
    rows = cursor.fetchall()
    tasks_list = []
    for row in rows:
        task = {
            "id": row[0],
            "text": row[1],
            "done": bool(row[2])
        }
        tasks_list.append(task)
    if done is None:
        return tasks_list
    filtered = []
    for task in tasks_list:
        if task['done'] == done:
            filtered.append(task)
    return filtered
@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    cursor.execute("SELECT id, text, done FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return {
        "id": task[0],
        "text": task[1],
        "done": bool(task[2])
    }