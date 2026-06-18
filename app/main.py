from fastapi import FastAPI

from app.routers import (
    courses_sqlalchemy,
    topics_sqlalchemy,
    students_sqlalchemy,
    exercises_sqlalchemy,
    enrollments_sqlalchemy,
    auth,
    attempts_sqlalchemy,
)

app = FastAPI(
    title="ControlTutor API",
    description="Backend para tutor académico con FastAPI",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "ControlTutor API funcionando"
    }


app.include_router(courses_sqlalchemy.router)
app.include_router(topics_sqlalchemy.router)
app.include_router(students_sqlalchemy.router)
app.include_router(enrollments_sqlalchemy.router)
app.include_router(auth.router)
app.include_router(exercises_sqlalchemy.router)
app.include_router(attempts_sqlalchemy.router)