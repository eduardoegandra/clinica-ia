import os
import psycopg2
from psycopg2 import pool
from dotenv import load_dotenv

load_dotenv()

# forca o client a usar UTF-8 na conexao, evita erro de encoding
# no windows quando o postgres manda mensagem de erro em portugues
os.environ["PGCLIENTENCODING"] = "UTF8"

# pool de conexoes: mantem entre 1 e 10 conexoes já abertas com o banco,
# reaproveitadas entre as requisicoes. Isso evita o custo de abrir/fechar
# uma conexao TCP nova a cada chamada da API, que e caro em tempo e
# recursos - especialmente sob varias requisicoes simultaneas.
_pool = psycopg2.pool.ThreadedConnectionPool(
    minconn=1,
    maxconn=10,
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    client_encoding="utf8",
)


def get_connection():
    """Pega uma conexao emprestada do pool (nao cria uma nova)."""
    return _pool.getconn()


def release_connection(conn):
    """Devolve a conexao pro pool, para ser reaproveitada depois.
    Chamar isso no lugar de conn.close()."""
    _pool.putconn(conn)