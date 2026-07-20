from fastapi import APIRouter, HTTPException
from app.db import get_connection, release_connection

router = APIRouter(prefix="/conversa", tags=["Conversa"])


@router.post("/")
def criar_conversa():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO conversa DEFAULT VALUES
        RETURNING id, data_criacao
        """
    )
    nova = cur.fetchone()
    conn.commit()
    cur.close()
    release_connection(conn)

    return {
        "id": nova[0],
        "data_criacao": nova[1],
    }


@router.get("/")
def listar_conversas():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, data_criacao FROM conversa ORDER BY id")
    linhas = cur.fetchall()
    cur.close()
    release_connection(conn)

    resultado = []
    for linha in linhas:
        resultado.append(
            {
                "id": linha[0],
                "data_criacao": linha[1],
            }
        )
    return resultado


@router.delete("/{conversa_id}")
def excluir_conversa(conversa_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM conversa WHERE id = %s", (conversa_id,))
    if cur.fetchone() is None:
        cur.close()
        release_connection(conn)
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")

    cur.execute("DELETE FROM conversa WHERE id = %s", (conversa_id,))
    conn.commit()
    cur.close()
    release_connection(conn)

    return {"mensagem": "Conversa excluida com sucesso"}