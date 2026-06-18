from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas import EnrollmentCreate
from app.dependencies import require_teacher
from app.models import Course, Enrollment, Student, User


router = APIRouter(
    tags=["Enrollments"]
)


@router.post("/courses/{course_id}/enrollments")
def enroll_student(
    course_id: int,
    enrollment: EnrollmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Curso no encontrado"
        )

    student = db.get(Student, enrollment.student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Estudiante no encontrado"
        )

    new_enrollment = Enrollment(
        course_id=course_id,
        student_id=enrollment.student_id
    )

    db.add(new_enrollment)

    try:
        db.commit()
        db.refresh(new_enrollment)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="El estudiante ya está matriculado en este curso"
        )

    return {
        "message": "Estudiante matriculado",
        "enrollment": new_enrollment
    }


@router.get("/courses/{course_id}/students")
def get_course_students(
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

    statement = (
        select(Student)
        .join(Enrollment)
        .where(Enrollment.course_id == course_id)
        .order_by(Student.id)
    )

    students = db.execute(statement).scalars().all()

    return students


@router.get("/students/{student_id}/courses")
def get_student_courses(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    student = db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Estudiante no encontrado"
        )

    statement = (
        select(Course)
        .join(Enrollment)
        .where(Enrollment.student_id == student_id)
        .order_by(Course.id)
    )

    courses = db.execute(statement).scalars().all()

    return courses


@router.delete("/courses/{course_id}/enrollments/{student_id}")
def delete_enrollment(
    course_id: int,
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    statement = (
        select(Enrollment)
        .where(Enrollment.course_id == course_id)
        .where(Enrollment.student_id == student_id)
    )

    enrollment = db.execute(statement).scalar_one_or_none()

    if enrollment is None:
        raise HTTPException(
            status_code=404,
            detail="Matrícula no encontrada"
        )

    db.delete(enrollment)
    db.commit()

    return {
        "message": "Matrícula eliminada"
    }