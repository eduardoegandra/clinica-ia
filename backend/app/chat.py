from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from app.db import get_connection
from app.agente import responder_paciente
from app.sentimento import avaliar_sentimento

router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    mensagem: str
    conversa_id: int | None = None  # se nao vier, cria uma conversa nova


def buscar_historico(conversa_id: int):
    """Busca todas as mensagens ja salvas dessa conversa, em ordem."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT remetente, texto FROM mensagem WHERE conversa_id = %s ORDER BY id",
        (conversa_id,),
    )
    linhas = cur.fetchall()
    cur.close()
    conn.close()
    return [{"remetente": r[0], "texto": r[1]} for r in linhas]


def salvar_mensagem(conversa_id: int, remetente: str, texto: str):
    """Salva uma mensagem no banco e devolve o id gerado."""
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
    conn.close()
    return novo_id


def criar_conversa_nova():
    """Cria uma conversa nova e devolve o id gerado."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO conversa DEFAULT VALUES RETURNING id")
    novo_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return novo_id


def salvar_sentimento(mensagem_id: int, sentimento: str):
    """Grava o sentimento na coluna da propria mensagem do paciente."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE mensagem SET sentimento = %s WHERE id = %s",
        (sentimento, mensagem_id),
    )
    conn.commit()
    cur.close()
    conn.close()


def processar_avaliacao_sentimento_fallback(mensagem_id: int, texto_paciente: str):
    """
    So roda quando o agente NAO incluiu a etiqueta de sentimento na propria
    resposta (caso raro - etiqueta ausente ou mal formatada). Usa a
    heuristica local como plano B, sem gastar nenhuma chamada de API extra.
    """
    sentimento = avaliar_sentimento(texto_paciente)
    salvar_sentimento(mensagem_id, sentimento)


@router.post("/")
def conversar(dados: ChatRequest, background_tasks: BackgroundTasks):
    # se nao veio conversa_id, essa e a primeira mensagem do paciente,
    # entao criamos uma conversa nova pra ele
    conversa_id = dados.conversa_id
    if conversa_id is None:
        conversa_id = criar_conversa_nova()

    # salva a mensagem do paciente antes de mandar pro agente
    mensagem_id = salvar_mensagem(conversa_id, "paciente", dados.mensagem)

    # busca o historico ja salvo (sem contar a mensagem que acabamos de
    # salvar, que vai ser passada separada pro agente)
    historico = buscar_historico(conversa_id)[:-1]

    # chama o agente de ia pra gerar a resposta - o sentimento vem embutido
    # na mesma chamada, sem precisar de uma segunda requisicao a API
    resposta_texto, sentimento = responder_paciente(
        conversa_id=conversa_id,
        mensagem_paciente=dados.mensagem,
        mensagens_anteriores=historico,
    )

    # salva a resposta do agente (ja sem a etiqueta de sentimento, que foi
    # removida dentro de responder_paciente)
    salvar_mensagem(conversa_id, "agente", resposta_texto)

    if sentimento:
        # o proprio agente ja classificou certo, so persiste no banco
        background_tasks.add_task(salvar_sentimento, mensagem_id, sentimento)
    else:
        # fallback raro: a etiqueta nao veio, usa a heuristica local
        background_tasks.add_task(
            processar_avaliacao_sentimento_fallback, mensagem_id, dados.mensagem
        )

    return {
        "conversa_id": conversa_id,
        "resposta": resposta_texto,
    }