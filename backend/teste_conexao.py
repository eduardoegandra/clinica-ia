import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

print("Valores lidos do .env:")
print("DB_HOST =", repr(os.getenv("DB_HOST")))
print("DB_PORT =", repr(os.getenv("DB_PORT")))
print("DB_NAME =", repr(os.getenv("DB_NAME")))
print("DB_USER =", repr(os.getenv("DB_USER")))
print("DB_PASSWORD =", repr(os.getenv("DB_PASSWORD")))
print()

try:
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        sslmode="disable",
        gssencmode="disable",
    )
    print("Conectou com sucesso!")
    conn.close()
except UnicodeDecodeError as e:
    print("Erro de decodificacao capturado. Mensagem real por baixo:")
    print(e.object.decode("latin-1"))
except Exception as e:
    print("Outro tipo de erro:", type(e).__name__, "-", e)