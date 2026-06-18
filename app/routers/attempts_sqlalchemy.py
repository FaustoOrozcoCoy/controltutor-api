from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_teacher
from app.models import Attempt, Exercise, Student, User
from app.schemas import AttemptCreate, AttemptUpdate
from app.llm_client import request_feedback_from_llm


router = APIRouter(
    tags=["Attempts"]
)


@router.post("/exercises/{exercise_id}/attempts")
def create_attempt(
    exercise_id: int,
    attempt: AttemptCreate,
    db: Session = Depends(get_db)
):

    exercise = db.get(Exercise, exercise_id)

    if exercise is None:
        raise HTTPException(
            status_code=404,
            detail="Ejercicio no encontrado"
        )

    student = db.get(Student, attempt.student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Estudiante no encontrado"
        )

    new_attempt = Attempt(
        exercise_id=exercise_id,
        student_id=attempt.student_id,
        answer=attempt.answer,
        score=None,
        feedback=None
    )

    db.add(new_attempt)
    db.commit()
    db.refresh(new_attempt)

    return {
        "message": "Intento registrado",
        "attempt": new_attempt
    }


@router.get("/exercises/{exercise_id}/attempts")
def get_attempts_by_exercise(
    exercise_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    exercise = db.get(Exercise, exercise_id)

    if exercise is None:
        raise HTTPException(
            status_code=404,
            detail="Ejercicio no encontrado"
        )

    statement = (
        select(Attempt)
        .where(Attempt.exercise_id == exercise_id)
        .order_by(Attempt.id)
    )

    attempts = db.execute(statement).scalars().all()

    return attempts


@router.get("/students/{student_id}/attempts")
def get_attempts_by_student(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Estudiante no encontrado"
        )

    statement = (
        select(Attempt)
        .where(Attempt.student_id == student_id)
        .order_by(Attempt.id)
    )

    attempts = db.execute(statement).scalars().all()

    return attempts


@router.get("/attempts/{attempt_id}")
def get_attempt(
    attempt_id: int,
    db: Session = Depends(get_db)
):

    attempt = db.get(Attempt, attempt_id)

    if attempt is None:
        raise HTTPException(
            status_code=404,
            detail="Intento no encontrado"
        )

    return attempt


@router.put("/attempts/{attempt_id}/feedback")
def update_attempt_feedback(
    attempt_id: int,
    updated_attempt: AttemptUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    attempt = db.get(Attempt, attempt_id)

    if attempt is None:
        raise HTTPException(
            status_code=404,
            detail="Intento no encontrado"
        )

    attempt.score = updated_attempt.score
    attempt.feedback = updated_attempt.feedback

    db.commit()
    db.refresh(attempt)

    return {
        "message": "Retroalimentación actualizada",
        "attempt": attempt
    }


@router.delete("/attempts/{attempt_id}")
def delete_attempt(
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    attempt = db.get(Attempt, attempt_id)

    if attempt is None:
        raise HTTPException(
            status_code=404,
            detail="Intento no encontrado"
        )

    db.delete(attempt)
    db.commit()

    return {
        "message": "Intento eliminado"
    }

@router.post("/attempts/{attempt_id}/ai-feedback")
def generate_ai_feedback(
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    attempt = db.get(Attempt, attempt_id)

    if attempt is None:
        raise HTTPException(
            status_code=404,
            detail="Intento no encontrado"
        )

    exercise = db.get(Exercise, attempt.exercise_id)

    if exercise is None:
        raise HTTPException(
            status_code=404,
            detail="Ejercicio no encontrado"
        )

    try:
        llm_result = request_feedback_from_llm(
            exercise_statement=exercise.statement,
            expected_answer=exercise.expected_answer,
            student_answer=attempt.answer
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    score = llm_result.get("score")
    feedback = llm_result.get("feedback")

    if score is None or feedback is None:
        raise HTTPException(
            status_code=502,
            detail="La respuesta del LLM no contiene score o feedback"
        )

    attempt.score = float(score)
    attempt.feedback = feedback

    db.commit()
    db.refresh(attempt)

    return {
        "message": "Retroalimentación generada con IA",
        "attempt": attempt,
        "llm_result": llm_result
    }