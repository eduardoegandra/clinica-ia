import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# forca o client a usar UTF-8 na conexao, evita erro de encoding
# no windows quando o postgres manda mensagem de erro em portugues
os.environ["PGCLIENTENCODING"] = "UTF8"


def get_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        client_encoding="utf8",
    )
    return conn