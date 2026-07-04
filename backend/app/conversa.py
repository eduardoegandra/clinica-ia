from fastapi import APIRouter, HTTPException
from app.db import get_connection

router = APIRouter(prefix="/conversa", tags=["Conversa"])


# Cadastro
# a conversa nao recebe nenhum dado do usuario no corpo, so cria um registro
# novo com a data_criacao preenchida automaticamente pelo banco (DEFAULT NOW())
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
    conn.close()

    return {
        "id": nova[0],
        "data_criacao": nova[1],
    }


# Listagem
@router.get("/")
def listar_conversas():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, data_criacao FROM conversa ORDER BY id")
    linhas = cur.fetchall()
    cur.close()
    conn.close()

    resultado = []
    for linha in linhas:
        resultado.append(
            {
                "id": linha[0],
                "data_criacao": linha[1],
            }
        )
    return resultado


# Exclusao
@router.delete("/{conversa_id}")
def excluir_conversa(conversa_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM conversa WHERE id = %s", (conversa_id,))
    if cur.fetchone() is None:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")

    # o ON DELETE CASCADE que colocamos no tabelas.sql cuida de apagar
    # as mensagens e agendamentos vinculados a essa conversa automaticamente
    cur.execute("DELETE FROM conversa WHERE id = %s", (conversa_id,))
    conn.commit()
    cur.close()
    conn.close()

    return {"mensagem": "Conversa excluida com sucesso"}