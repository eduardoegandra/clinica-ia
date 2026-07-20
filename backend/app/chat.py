from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from app.db import get_connection, release_connection
from app.agente import responder_paciente
from app.sentimento import avaliar_sentimento

router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    mensagem: str
    conversa_id: int | None = None


def buscar_historico(conversa_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT remetente, texto FROM mensagem WHERE conversa_id = %s ORDER BY id",
        (conversa_id,),
    )
    linhas = cur.fetchall()
    cur.close()
    release_connection(conn)
    return [{"remetente": r[0], "texto": r[1]} for r in linhas]


def salvar_mensagem(conversa_id: int, remetente: str, texto: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO mensagem (remetente, texto, conversa_id)
        VALUES (%s, %s, %s)
        RETURNING id
        """,
        (remetente, texto, conversa_id),
    )
    novo_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    release_connection(conn)
    return novo_id


def criar_conversa_nova():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO conversa DEFAULT VALUES RETURNING id")
    novo_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    release_connection(conn)
    return novo_id


def salvar_sentimento(mensagem_id: int, sentimento: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE mensagem SET sentimento = %s WHERE id = %s",
        (sentimento, mensagem_id),
    )
    conn.commit()
    cur.close()
    release_connection(conn)


def processar_avaliacao_sentimento_fallback(mensagem_id: int, texto_paciente: str):
    sentimento = avaliar_sentimento(texto_paciente)
    salvar_sentimento(mensagem_id, sentimento)


@router.post("/")
def conversar(dados: ChatRequest, background_tasks: BackgroundTasks):
    conversa_id = dados.conversa_id
    if conversa_id is None:
        conversa_id = criar_conversa_nova()

    mensagem_id = salvar_mensagem(conversa_id, "paciente", dados.mensagem)

    historico = buscar_historico(conversa_id)[:-1]

    resposta_texto, sentimento = responder_paciente(
        conversa_id=conversa_id,
        mensagem_paciente=dados.mensagem,
        mensagens_anteriores=historico,
    )

    salvar_mensagem(conversa_id, "agente", resposta_texto)

    if sentimento:
        background_tasks.add_task(salvar_sentimento, mensagem_id, sentimento)
    else:
        background_tasks.add_task(
            processar_avaliacao_sentimento_fallback, mensagem_id, dados.mensagem
        )

    return {
        "conversa_id": conversa_id,
        "resposta": resposta_texto,
    }