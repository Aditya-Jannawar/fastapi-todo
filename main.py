from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import ToDo

from fastapi.middleware.cors import CORSMiddleware



Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI ToDo App 🚀")

# Dependency - get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ✅ Create a ToDo
@app.post("/todos/")
def create_todo(title: str, description: str = "", db: Session = Depends(get_db)):
    todo = ToDo(title=title, description=description)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo

# 📜 Get all ToDos
@app.get("/todos/")
def read_todos(db: Session = Depends(get_db)):
    return db.query(ToDo).all()

# 🔍 Get single ToDo by ID
@app.get("/todos/{todo_id}")
def read_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(ToDo).filter(ToDo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="ToDo not found")
    return todo

# 🔄 Update ToDo
@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, title: str, description: str, completed: bool, db: Session = Depends(get_db)):
    todo = db.query(ToDo).filter(ToDo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="ToDo not found")
    todo.title = title
    todo.description = description
    todo.completed = completed
    db.commit()
    return todo

# ❌ Delete ToDo
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(ToDo).filter(ToDo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="ToDo not found")
    db.delete(todo)
    db.commit()
    return {"msg": "Deleted successfully"}


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
