from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.db import get_db
from app.schemas import CourseCreate, CourseUpdate
from app.dependencies import require_teacher
from app.models import Course, User

router = APIRouter(
    prefix="/courses",
    tags=["Courses"]
)


@router.get("/")
def get_courses(db: Session = Depends(get_db)):

    statement = select(Course).order_by(Course.id)
    courses = db.execute(statement).scalars().all()

    return courses


@router.post("/")
def create_course(
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    new_course = Course(
        name=course.name
    )

    db.add(new_course)
    db.commit()
    db.refresh(new_course)

    return {
        "message": "Curso creado",
        "course": new_course
    }


@router.get("/{course_id}")
def get_course(
    course_id: int,
    db: Session = Depends(get_db)
):

    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Curso no encontrado"
        )

    return course

@router.put("/{course_id}")
def update_course(
    course_id: int,
    updated_course: CourseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Curso no encontrado"
        )

    course.name = updated_course.name

    db.commit()
    db.refresh(course)

    return {
        "message": "Curso actualizado",
        "course": course
    }

@router.delete("/{course_id}")
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Curso no encontrado"
        )

    db.delete(course)
    db.commit()

    return {
        "message": "Curso eliminado",
        "course": course
    }