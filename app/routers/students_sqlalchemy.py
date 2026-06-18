from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Student
from app.schemas import StudentCreate


router = APIRouter(
    prefix="/students",
    tags=["Students"]
)


@router.get("/")
def get_students(db: Session = Depends(get_db)):

    statement = select(Student).order_by(Student.id)
    students = db.execute(statement).scalars().all()

    return students


@router.post("/")
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db)
):

    new_student = Student(
        name=student.name,
        email=student.email
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": "Estudiante creado",
        "student": new_student
    }


@router.get("/{student_id}")
def get_student(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Estudiante no encontrado"
        )

    return student