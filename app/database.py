courses = [
    {
        "id": 1,
        "name": "Control Automático I"
    },
    {
        "id": 2,
        "name": "Circuitos 2"
    }
]


topics = [
    {
        "id": 1,
        "course_id": 1,
        "title": "Sistemas de primer orden",
        "description": "Modelado y análisis de sistemas de primer orden"
    },
    {
        "id": 2,
        "course_id": 1,
        "title": "Sistemas de segundo orden",
        "description": "Respuesta transitoria, sobreimpulso y tiempo de establecimiento"
    },
    {
        "id": 3,
        "course_id": 2,
        "title": "Análisis sinusoidal en estado estable",
        "description": "Fasores, impedancia y potencia en AC"
    }
]

students = [
    {
        "id": 1,
        "name": "Juan Pérez",
        "email": "juan@example.com"
    },
    {
        "id": 2,
        "name": "María Gómez",
        "email": "maria@example.com"
    }
]


enrollments = [
    {
        "id": 1,
        "student_id": 1,
        "course_id": 1
    },
    {
        "id": 2,
        "student_id": 2,
        "course_id": 1
    }
]


def get_next_id(items: list[dict]) -> int:
    if not items:
        return 1

    return max(item["id"] for item in items) + 1