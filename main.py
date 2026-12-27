
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal, engine, Base
from models import Todo as TodoModel
from schemas import TodoCreate, Todo
from typing import Generator

app = FastAPI()

Base.metadata.create_all(bind=engine)

# Database dependency
def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {
        "message": "Welcome to Todo API",
        "status": "Success"
    }

# POST - Create Todo
@app.post("/todos", response_model=Todo)
def create(todo: TodoCreate, db: Session = Depends(get_db)):

    db_todo = TodoModel(**todo.model_dump())

    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)


    return db_todo

# GET - All todos

@app.get("/todos",response_model=list[Todo])

def read_todos(db:Session=Depends(get_db)):
    return db.query(TodoModel).all()

# GET - Get a single todo

@app.get("/todos/{todo_id}", response_model=Todo)
def read_todo(todo_id:int, db:Session=Depends(get_db)):
    todo = db.query(TodoModel).filter(TodoModel.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo    

@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id:int, updated:TodoCreate, db:Session=Depends(get_db)):
    todo = db.query(TodoModel).filter(TodoModel.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="todo not found")
    for key,value in updated.dict().items():
        setattr(todo,key,value)
    db.commit()
    db.refresh(todo) 
    return todo           

# delete todo
@app.delete("/todos/{todo_id}")    
def delete_todo(todo_id:int, db: Session = Depends(get_db)):
    todo = db.query(TodoModel).filter(TodoModel.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, details = "todo not found")
    db.delete(todo)
    db.commit()
    return {"message":"Todo deleted successfully"}    