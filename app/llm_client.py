import os
import json

import httpx
from dotenv import load_dotenv


load_dotenv()


OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")


def request_feedback_from_llm(
    exercise_statement: str,
    expected_answer: str | None,
    student_answer: str
) -> dict:
    if OPENROUTER_API_KEY is None:
        raise RuntimeError("OPENROUTER_API_KEY no está configurada")

    system_prompt = """
Eres un evaluador académico de ingeniería electrónica y control automático.
Debes evaluar respuestas de estudiantes de forma justa, breve y útil.

Devuelve únicamente JSON válido con esta estructura:
{
  "score": number,
  "feedback": "texto breve",
  "detected_errors": ["error 1", "error 2"],
  "recommendation": "siguiente paso recomendado"
}

La nota debe estar entre 0.0 y 5.0.
No agregues texto fuera del JSON.
"""

    user_prompt = f"""
Enunciado del ejercicio:
{exercise_statement}

Respuesta esperada:
{expected_answer or "No se proporcionó respuesta esperada."}

Respuesta del estudiante:
{student_answer}

Evalúa la respuesta.
"""

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "temperature": 0.2,
        "max_tokens": 500
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    response = httpx.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()
    content = data["choices"][0]["message"]["content"]

    try:
        return json.loads(content)

    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"El modelo no devolvió JSON válido: {content}"
        ) from exc