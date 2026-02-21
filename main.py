# from fastapi import FastAPI

# # Create the app
# app = FastAPI()


# # Create a simple endpoint
# @app.get("/")
# def home():
#     return {"message": "Hello, World!"}

# students = [
#     {"id": 1, "name": "Ali Khan", "age": 20, "email": "ali@example.com"},
#     {"id": 2, "name": "Fatima Ahmed", "age": 22, "email": "fatima@example.com"},
#     {"id": 3, "name": "Hassan Raza", "age": 19, "email": "hassan@example.com"},
#     {"id": 4, "name": "Zainab Malik", "age": 21, "email": "zainab@example.com"},
# ]

# @app.get("/students")
# def get_all_students():
#     return students

# @app.get("/students/{student_id}")
# def get_student(student_id: int):
#     for student in students:
#         if student["id"] == student_id:
#             return student
#     return {"error": "Student not found"}



#AB DATA TABLE MEN SAVE HOGA 

from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import SQLModel, Field, Session, create_engine, select
import os
from dotenv import load_dotenv

load_dotenv()

# Database setup
DATABASE_URL = os.environ.get("DATABASE_URL")
assert DATABASE_URL is not None, "DATABASE_URL environment variable is not set"
engine = create_engine(DATABASE_URL)




def create_db():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


# Models
class StudentBase(SQLModel):
    name: str
    age: int
    email: str


class Student(StudentBase, table=True):
    id: int | None = Field(default=None, primary_key=True)


class StudentCreate(StudentBase):
    pass


# App
app = FastAPI()


@app.on_event("startup")
def on_startup():
    create_db()


@app.post("/students", response_model=Student)
def create_student(student: StudentCreate, session: Session = Depends(get_session)):
    db_student = Student.model_validate(student)
    session.add(db_student)
    session.commit()
    session.refresh(db_student)
    return db_student


@app.get("/students")
def list_students(session: Session = Depends(get_session)):
    students = session.exec(select(Student)).all()
    return students


@app.get("/students/{student_id}")
def get_student(student_id: int, session: Session = Depends(get_session)):
    student = session.get(Student, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@app.put("/students/{student_id}")
def update_student(
    student_id: int,
    student_data: StudentCreate,
    session: Session = Depends(get_session)
):
    student = session.get(Student, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = student_data.name
    student.age = student_data.age
    student.email = student_data.email

    session.commit()
    session.refresh(student)
    return student


@app.delete("/students/{student_id}")
def delete_student(student_id: int, session: Session = Depends(get_session)):
    student = session.get(Student, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    session.delete(student)
    session.commit()
    return {"message": "Student deleted"}
