from pydantic import BaseModel


class CourseCreate(BaseModel):
    name: str


class CourseUpdate(BaseModel):
    name: str


class TopicCreate(BaseModel):
    title: str
    description: str | None = None


class TopicUpdate(BaseModel):
    title: str
    description: str | None = None

class StudentCreate(BaseModel):
    name: str
    email: str


class StudentUpdate(BaseModel):
    name: str
    email: str


class EnrollmentCreate(BaseModel):
    student_id: int

class UserCreate(BaseModel):
    email: str
    password: str
    role: str = "student"


class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ExerciseCreate(BaseModel):
    title: str
    statement: str
    expected_answer: str | None = None


class ExerciseUpdate(BaseModel):
    title: str
    statement: str
    expected_answer: str | None = None


class AttemptCreate(BaseModel):
    student_id: int
    answer: str


class AttemptUpdate(BaseModel):
    score: float | None = None
    feedback: str | None = None