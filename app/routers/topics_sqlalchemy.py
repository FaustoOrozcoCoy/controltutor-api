from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas import TopicCreate, TopicUpdate
from app.dependencies import require_teacher
from app.models import Course, Topic, User


router = APIRouter(
    tags=["Topics"]
)


@router.get("/courses/{course_id}/topics")
def get_topics_by_course(
    course_id: int,
    db: Session = Depends(get_db)
):

    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Curso no encontrado"
        )

    statement = (
        select(Topic)
        .where(Topic.course_id == course_id)
        .order_by(Topic.id)
    )

    topics = db.execute(statement).scalars().all()

    return topics


@router.post("/courses/{course_id}/topics")
def create_topic(
    course_id: int,
    topic: TopicCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Curso no encontrado"
        )

    new_topic = Topic(
        course_id=course_id,
        title=topic.title,
        description=topic.description
    )

    db.add(new_topic)
    db.commit()
    db.refresh(new_topic)

    return {
        "message": "Tema creado",
        "topic": new_topic
    }


@router.get("/topics/{topic_id}")
def get_topic(
    topic_id: int,
    db: Session = Depends(get_db)
):

    topic = db.get(Topic, topic_id)

    if topic is None:
        raise HTTPException(
            status_code=404,
            detail="Tema no encontrado"
        )

    return topic


@router.put("/topics/{topic_id}")
def update_topic(
    topic_id: int,
    updated_topic: TopicUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    topic = db.get(Topic, topic_id)

    if topic is None:
        raise HTTPException(
            status_code=404,
            detail="Tema no encontrado"
        )

    topic.title = updated_topic.title
    topic.description = updated_topic.description

    db.commit()
    db.refresh(topic)

    return {
        "message": "Tema actualizado",
        "topic": topic
    }


@router.delete("/topics/{topic_id}")
def delete_topic(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):

    topic = db.get(Topic, topic_id)

    if topic is None:
        raise HTTPException(
            status_code=404,
            detail="Tema no encontrado"
        )

    db.delete(topic)
    db.commit()

    return {
        "message": "Tema eliminado",
        "topic": topic
    }