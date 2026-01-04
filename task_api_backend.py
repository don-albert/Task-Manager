from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import json
import os
from enum import Enum

app = FastAPI(
    title="Task Management API",
    description="RESTful API for managing tasks with priority levels and categories",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data storage
DATA_FILE = "tasks.json"
tasks_db = []
task_id_counter = 1

class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class Status(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: Priority = Priority.MEDIUM
    category: Optional[str] = "general"
    due_date: Optional[str] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[Priority] = None
    status: Optional[Status] = None
    category: Optional[str] = None
    due_date: Optional[str] = None

class Task(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: Priority
    status: Status
    category: str
    due_date: Optional[str]
    created_at: str
    updated_at: str

def load_tasks():
    """Load tasks from JSON file"""
    global tasks_db, task_id_counter
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            tasks_db = data.get('tasks', [])
            task_id_counter = data.get('next_id', 1)

def save_tasks():
    """Save tasks to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump({
            'tasks': tasks_db,
            'next_id': task_id_counter
        }, f, indent=2)

# Load tasks on startup
load_tasks()

@app.get("/")
def root():
    return {
        "message": "Task Management API",
        "version": "1.0.0",
        "total_tasks": len(tasks_db),
        "endpoints": {
            "GET /tasks": "List all tasks",
            "POST /tasks": "Create a new task",
            "GET /tasks/{id}": "Get a specific task",
            "PUT /tasks/{id}": "Update a task",
            "DELETE /tasks/{id}": "Delete a task",
            "GET /stats": "Get task statistics"
        }
    }

@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task: TaskCreate):
    """Create a new task"""
    global task_id_counter
    
    now = datetime.now().isoformat()
    new_task = {
        "id": task_id_counter,
        "title": task.title,
        "description": task.description,
        "priority": task.priority.value,
        "status": Status.TODO.value,
        "category": task.category or "general",
        "due_date": task.due_date,
        "created_at": now,
        "updated_at": now
    }
    
    tasks_db.append(new_task)
    task_id_counter += 1
    save_tasks()
    
    return new_task

@app.get("/tasks", response_model=List[Task])
def list_tasks(
    status: Optional[Status] = None,
    priority: Optional[Priority] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """List tasks with optional filtering"""
    filtered_tasks = tasks_db.copy()
    
    if status:
        filtered_tasks = [t for t in filtered_tasks if t['status'] == status.value]
    
    if priority:
        filtered_tasks = [t for t in filtered_tasks if t['priority'] == priority.value]
    
    if category:
        filtered_tasks = [t for t in filtered_tasks if t['category'].lower() == category.lower()]
    
    if search:
        search_lower = search.lower()
        filtered_tasks = [
            t for t in filtered_tasks 
            if search_lower in t['title'].lower() or 
               (t['description'] and search_lower in t['description'].lower())
        ]
    
    # Sort by priority and creation date
    priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
    filtered_tasks.sort(
        key=lambda x: (priority_order.get(x['priority'], 99), x['created_at']),
        reverse=False
    )
    
    return filtered_tasks[offset:offset + limit]

@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    """Get a specific task by ID"""
    task = next((t for t in tasks_db if t['id'] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_update: TaskUpdate):
    """Update an existing task"""
    task = next((t for t in tasks_db if t['id'] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    update_data = task_update.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        if value is not None:
            if isinstance(value, Enum):
                task[field] = value.value
            else:
                task[field] = value
    
    task['updated_at'] = datetime.now().isoformat()
    save_tasks()
    
    return task

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    """Delete a task"""
    global tasks_db
    task = next((t for t in tasks_db if t['id'] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    tasks_db = [t for t in tasks_db if t['id'] != task_id]
    save_tasks()
    
    return {"message": "Task deleted successfully", "id": task_id}

@app.get("/stats")
def get_statistics():
    """Get task statistics"""
    if not tasks_db:
        return {
            "total": 0,
            "by_status": {},
            "by_priority": {},
            "by_category": {}
        }
    
    stats = {
        "total": len(tasks_db),
        "by_status": {},
        "by_priority": {},
        "by_category": {}
    }
    
    for task in tasks_db:
        # Count by status
        status = task['status']
        stats['by_status'][status] = stats['by_status'].get(status, 0) + 1
        
        # Count by priority
        priority = task['priority']
        stats['by_priority'][priority] = stats['by_priority'].get(priority, 0) + 1
        
        # Count by category
        category = task['category']
        stats['by_category'][category] = stats['by_category'].get(category, 0) + 1
    
    return stats

@app.post("/tasks/{task_id}/complete")
def mark_complete(task_id: int):
    """Mark a task as completed"""
    task = next((t for t in tasks_db if t['id'] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task['status'] = Status.COMPLETED.value
    task['updated_at'] = datetime.now().isoformat()
    save_tasks()
    
    return {"message": "Task marked as completed", "task": task}

@app.post("/tasks/{task_id}/start")
def start_task(task_id: int):
    """Mark a task as in progress"""
    task = next((t for t in tasks_db if t['id'] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task['status'] = Status.IN_PROGRESS.value
    task['updated_at'] = datetime.now().isoformat()
    save_tasks()
    
    return {"message": "Task started", "task": task}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)