from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import json, os, uuid

app = FastAPI()
DATA_FILE = "tasks.json"

def load_tasks():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    with open(DATA_FILE, "w") as f:
        json.dump(tasks, f, indent=2)

class Task(BaseModel):
    title: str

URGENT_WORDS = ["urgent", "asap", "today", "now", "important"]
LOW_WORDS = ["someday", "later", "maybe", "eventually"]

def infer_priority(title: str) -> str:
    t = title.lower()
    if any(w in t for w in URGENT_WORDS):
        return "high"
    if any(w in t for w in LOW_WORDS):
        return "low"
    return "medium"

@app.get("/api/tasks")
def get_tasks():
    return load_tasks()

@app.post("/api/tasks")
def add_task(task: Task):
    tasks = load_tasks()
    new_task = {
        "id": str(uuid.uuid4()),
        "title": task.title,
        "completed": False,
        "priority": infer_priority(task.title)
    }
    tasks.append(new_task)
    save_tasks(tasks)
    return new_task

@app.patch("/api/tasks/{task_id}/complete")
def complete_task(task_id: str):
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["completed"] = not t["completed"]
            save_tasks(tasks)
            return t
    raise HTTPException(404, "Task not found")

@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: str):
    tasks = load_tasks()
    tasks = [t for t in tasks if t["id"] != task_id]
    save_tasks(tasks)
    return {"status": "deleted"}

app.mount("/", StaticFiles(directory="static", html=True), name="static")