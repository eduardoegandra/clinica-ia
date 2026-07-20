from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.db import get_connection, release_connection

router = APIRouter(prefix="/mensagem", tags=["Mensagem"])


class MensagemCreate(BaseModel):
    remetente: str
    texto: str
    conversa_id: int


@router.post("/")
def criar_mensagem(dados: MensagemCreate):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM conversa WHERE id = %s", (dados.conversa_id,))
    if cur.fetchone() is None:
        cur.close()
        release_connection(conn)
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")

    cur.execute(
        """
        INSERT INTO mensagem (remetente, texto, conversa_id)
        VALUES (%s, %s, %s)
        RETURNING id, remetente, texto, data_criacao, conversa_id
        """,
        (dados.remetente, dados.texto, dados.conversa_id),
    )
    nova = cur.fetchone()
    conn.commit()
    cur.close()
    release_connection(conn)

    return {
        "id": nova[0],
        "remetente": nova[1],
        "texto": nova[2],
        "data_criacao": nova[3],
        "conversa_id": nova[4],
    }


@router.get("/")
def listar_mensagens(conversa_id: int | None = None):
    conn = get_connection()
    cur = conn.cursor()

    if conversa_id is not None:
        cur.execute(
            """
            SELECT id, remetente, texto, data_criacao, conversa_id
            FROM mensagem
            WHERE conversa_id = %s
            ORDER BY id
            """,
            (conversa_id,),
        )
    else:
        cur.execute(
            "SELECT id, remetente, texto, data_criacao, conversa_id FROM mensagem ORDER BY id"
        )

    linhas = cur.fetchall()
    cur.close()
    release_connection(conn)

    resultado = []
    for linha in linhas:
        resultado.append(
            {
                "id": linha[0],
                "remetente": linha[1],
                "texto": linha[2],
                "data_criacao": linha[3],
                "conversa_id": linha[4],
            }
        )
    return resultado