import psycopg
from psycopg.rows import dict_row


DATABASE_URL = (
    "postgresql://controltutor_user:"
    "controltutor_password@localhost:5432/controltutor_db"
)


def get_connection():
    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    )