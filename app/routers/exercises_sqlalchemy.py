from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_teacher
from app.models import Exercise, Topic, User
from app.schemas import ExerciseCreate, ExerciseUpdate


router = APIRouter(
    tags=["Exercises"]
)


@router.get("/topics/{topic_id}/exercises")
def get_exercises_by_topic(
    topic_id: int,
    db: Session = Depends(get_db)
):

    topic = db.get(Topic, topic_id)

    if topic is None:
        raise HTTPException(
            status_code=404,
            detail="Tema no encontrado"
        )

    statement = (
        select(Exercise)
        .where(Exercise.topic_id == topic_id)
        .order_by(Exercise.id)
    )

    exercises = db.execute(statement).scalars().all()

    return exercises


@router.post("/topics/{topic_id}/exercises")
def create_exercise(
    topic_id: int,
    exercise: ExerciseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    topic = db.get(Topic, topic_id)

    if topic is None:
        raise HTTPException(
            status_code=404,
            detail="Tema no encontrado"
        )

    new_exercise = Exercise(
        topic_id=topic_id,
        title=exercise.title,
        statement=exercise.statement,
        expected_answer=exercise.expected_answer
    )

    db.add(new_exercise)
    db.commit()
    db.refresh(new_exercise)

    return {
        "message": "Ejercicio creado",
        "exercise": new_exercise
    }


@router.get("/exercises/{exercise_id}")
def get_exercise(
    exercise_id: int,
    db: Session = Depends(get_db)
):

    exercise = db.get(Exercise, exercise_id)

    if exercise is None:
        raise HTTPException(
            status_code=404,
            detail="Ejercicio no encontrado"
        )

    return exercise


@router.put("/exercises/{exercise_id}")
def update_exercise(
    exercise_id: int,
    updated_exercise: ExerciseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    exercise = db.get(Exercise, exercise_id)

    if exercise is None:
        raise HTTPException(
            status_code=404,
            detail="Ejercicio no encontrado"
        )

    exercise.title = updated_exercise.title
    exercise.statement = updated_exercise.statement
    exercise.expected_answer = updated_exercise.expected_answer

    db.commit()
    db.refresh(exercise)

    return {
        "message": "Ejercicio actualizado",
        "exercise": exercise
    }


@router.delete("/exercises/{exercise_id}")
def delete_exercise(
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

    db.delete(exercise)
    db.commit()

    return {
        "message": "Ejercicio eliminado"
    }