from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.db import get_connection, release_connection

router = APIRouter(prefix="/conteudo", tags=["Conteudo"])


class ConteudoCreate(BaseModel):
    titulo: str
    descricao: Optional[str] = None
    texto: str


class ConteudoUpdate(BaseModel):
    titulo: str
    descricao: Optional[str] = None
    texto: str


@router.post("/")
def criar_conteudo(dados: ConteudoCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO conteudo (titulo, descricao, texto)
        VALUES (%s, %s, %s)
        RETURNING id, titulo, descricao, texto, data_criacao
        """,
        (dados.titulo, dados.descricao, dados.texto),
    )
    novo = cur.fetchone()
    conn.commit()
    cur.close()
    release_connection(conn)

    return {
        "id": novo[0],
        "titulo": novo[1],
        "descricao": novo[2],
        "texto": novo[3],
        "data_criacao": novo[4],
    }


@router.get("/")
def listar_conteudos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, titulo, descricao, texto, data_criacao FROM conteudo ORDER BY id"
    )
    linhas = cur.fetchall()
    cur.close()
    release_connection(conn)

    resultado = []
    for linha in linhas:
        resultado.append(
            {
                "id": linha[0],
                "titulo": linha[1],
                "descricao": linha[2],
                "texto": linha[3],
                "data_criacao": linha[4],
            }
        )
    return resultado


@router.put("/{conteudo_id}")
def alterar_conteudo(conteudo_id: int, dados: ConteudoUpdate):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM conteudo WHERE id = %s", (conteudo_id,))
    if cur.fetchone() is None:
        cur.close()
        release_connection(conn)
        raise HTTPException(status_code=404, detail="Conteudo nao encontrado")

    cur.execute(
        """
        UPDATE conteudo
        SET titulo = %s, descricao = %s, texto = %s
        WHERE id = %s
        RETURNING id, titulo, descricao, texto, data_criacao
        """,
        (dados.titulo, dados.descricao, dados.texto, conteudo_id),
    )
    atualizado = cur.fetchone()
    conn.commit()
    cur.close()
    release_connection(conn)

    return {
        "id": atualizado[0],
        "titulo": atualizado[1],
        "descricao": atualizado[2],
        "texto": atualizado[3],
        "data_criacao": atualizado[4],
    }


@router.delete("/{conteudo_id}")
def excluir_conteudo(conteudo_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM conteudo WHERE id = %s", (conteudo_id,))
    if cur.fetchone() is None:
        cur.close()
        release_connection(conn)
        raise HTTPException(status_code=404, detail="Conteudo nao encontrado")

    cur.execute("DELETE FROM conteudo WHERE id = %s", (conteudo_id,))
    conn.commit()
    cur.close()
    release_connection(conn)

    return {"mensagem": "Conteudo excluido com sucesso"}