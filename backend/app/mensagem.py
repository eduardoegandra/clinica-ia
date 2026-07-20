from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.db import get_connection, release_connection


router = APIRouter(prefix="/mensagem", tags=["Mensagem"])

PREFIXO_AGENDAMENTO = "AGENDAMENTO_CONFIRMADO|"


class MensagemCreate(BaseModel):
    remetente: str
    texto: str
    conversa_id: int


@router.post("/")
def criar_mensagem(dados: MensagemCreate):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("SELECT id FROM conversa WHERE id = %s", (dados.conversa_id,))
        if cur.fetchone() is None:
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

        return {
            "id": nova[0],
            "remetente": nova[1],
            "texto": nova[2],
            "data_criacao": nova[3],
            "conversa_id": nova[4],
        }

    finally:
        cur.close()
        release_connection(conn)


@router.get("/")
def listar_mensagens(conversa_id: int | None = None):
    conn = get_connection()
    cur = conn.cursor()

    try:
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
                """
                SELECT id, remetente, texto, data_criacao, conversa_id
                FROM mensagem
                ORDER BY id
                """
            )

        linhas = cur.fetchall()

        resultado = []
        for linha in linhas:
            texto = linha[2] or ""

            if texto.startswith(PREFIXO_AGENDAMENTO):
                continue

            resultado.append(
                {
                    "id": linha[0],
                    "remetente": linha[1],
                    "texto": texto,
                    "data_criacao": linha[3],
                    "conversa_id": linha[4],
                }
            )

        return resultado

    finally:
        cur.close()
        release_connection(conn)