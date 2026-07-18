import os
import re
from datetime import date
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from dotenv import load_dotenv

from app.base_conhecimento import buscar_base_conhecimento
from app.agendamento import agendar_horario as executar_agendamento

load_dotenv()


def criar_tool_agendamento(conversa_id: int):
    """
    Cria a tool agendar_horario ja amarrada a uma conversa especifica.
    Fazemos isso porque o Gemini so deve preencher os dados que o PACIENTE
    fornece (nome, telefone, dia, horario) - o conversa_id e um detalhe
    interno do nosso sistema que o agente nao precisa saber que existe.
    """

    @tool
    def agendar_horario(nome_paciente: str, telefone_paciente: str, data_consulta: str, horario: str) -> dict:
        """
        Tenta agendar uma consulta na clinica para o paciente.
        Use essa ferramenta somente quando o paciente ja tiver fornecido
        TODOS os dados necessarios: nome completo, telefone, dia desejado
        (formato AAAA-MM-DD) e horario desejado (formato HH:MM).
        A clinica so agenda de segunda a sexta-feira, das 09:00 as 18:00.
        Se algum dado estiver faltando, NAO chame essa ferramenta - primeiro
        pergunte ao paciente o que falta.
        """
        return executar_agendamento(
            nome_paciente=nome_paciente,
            telefone_paciente=telefone_paciente,
            data_consulta=data_consulta,
            horario=horario,
            conversa_id=conversa_id,
        )

    return agendar_horario


def montar_prompt_sistema():
    """
    Monta o prompt de sistema do agente, incluindo a base de conhecimento
    da clinica lida direto do banco. Chamamos isso a cada mensagem porque
    a base de conhecimento pode mudar (via CRUD de Conteudo) a qualquer momento.
    """
    contexto = buscar_base_conhecimento()
    hoje = date.today().strftime("%Y-%m-%d")

    return f"""Voce e o assistente virtual da Clinica Vida Plena. Seu papel e
atender pacientes de forma educada, clara e objetiva, respondendo duvidas
sobre a clinica e ajudando a agendar consultas.

Data de hoje: {hoje}

Use SOMENTE as informacoes abaixo para responder sobre a clinica. Se o
paciente perguntar algo que nao esta nessas informacoes, diga que nao tem
essa informacao disponivel e sugira que ele ligue para a clinica - NUNCA
invente informacoes que nao estao aqui.

Informacoes da Clinica Vida Plena:
{contexto}

Sobre agendamentos:
- Para agendar, voce precisa que o paciente informe: nome completo, telefone,
dia desejado e horario desejado.
- Se faltar algum desses dados, PERGUNTE ao paciente antes de tentar agendar.
- So use a ferramenta de agendamento quando tiver TODOS os dados.
- IMPORTANTE: voce NAO deve calcular ou adivinhar sozinho se uma data cai em
um dia da semana valido (segunda a sexta) ou se um horario esta dentro do
expediente. Esses calculos sao feitos pela propria ferramenta de agendamento,
que e confiavel. Sempre que tiver todos os dados (nome, telefone, data e
horario), CHAME a ferramenta e deixe ela validar - nunca recuse um
agendamento por conta propria antes de tentar. Se a ferramenta recusar,
explique ao paciente o motivo que ELA retornou, sem adicionar suposicoes
suas sobre datas ou dias da semana.

Seja sempre educado e breve nas respostas, como um atendente de clinica de
verdade seria.

Alem de responder o paciente, voce precisa classificar o sentimento dele com
base na mensagem mais recente que ELE enviou (nunca com base na sua propria
resposta). Essa classificacao e de uso interno do sistema e o paciente NUNCA
deve saber que ela existe.

Ao final de TODA resposta sua, em uma linha separada, inclua exatamente uma
destas 3 etiquetas (nada mais nessa linha, nem pontuacao extra):
===SENTIMENTO:satisfeito===
===SENTIMENTO:neutro===
===SENTIMENTO:insatisfeito===

Use "satisfeito" quando o paciente demonstrar contentamento, agradecimento
ou elogio. Use "insatisfeito" quando demonstrar reclamacao, frustracao ou
irritacao. Use "neutro" para perguntas ou pedidos comuns, sem carga
emocional evidente (isso cobre a maioria das mensagens). SEMPRE inclua essa
etiqueta, em toda resposta, sem excecao."""


def montar_historico_mensagens(mensagens_anteriores):
    """
    Converte o historico de mensagens salvas no banco (lista de dicts com
    'remetente' e 'texto') para o formato de mensagens que o LangChain espera.
    """
    historico = []
    for msg in mensagens_anteriores:
        if msg["remetente"] == "paciente":
            historico.append(HumanMessage(content=msg["texto"]))
        else:
            historico.append(AIMessage(content=msg["texto"]))
    return historico


def extrair_texto(conteudo):
    """
    Extrai o texto puro da resposta do modelo. Dependendo da versao do
    langchain-google-genai, o conteudo pode vir como uma string simples ou
    como uma lista de blocos (quando o modelo usa "thinking" internamente,
    ele anexa uma assinatura tecnica que nao nos interessa). Essa funcao
    normaliza os dois formatos possiveis para sempre devolver so o texto.
    """
    if isinstance(conteudo, str):
        return conteudo

    if isinstance(conteudo, list):
        partes_texto = []
        for parte in conteudo:
            if isinstance(parte, dict) and parte.get("type") == "text":
                partes_texto.append(parte["text"])
            elif isinstance(parte, str):
                partes_texto.append(parte)
        return "".join(partes_texto)

    return str(conteudo)


# regex que encontra a etiqueta ===SENTIMENTO:xxx=== no final do texto,
# aceitando espacos/quebras de linha ao redor e ignorando maiusc/minusc
_REGEX_ETIQUETA_SENTIMENTO = re.compile(
    r"\s*===\s*SENTIMENTO\s*:\s*(satisfeito|neutro|insatisfeito)\s*===\s*$",
    re.IGNORECASE,
)


def separar_resposta_e_sentimento(texto: str):
    """
    Separa o texto que vai pro paciente da etiqueta de sentimento que o
    agente deve ter incluido no final (ex: "===SENTIMENTO:satisfeito===").
    Devolve uma tupla (resposta_limpa, sentimento_ou_none). Se a etiqueta
    nao for encontrada (o modelo esqueceu de incluir), devolve None no
    sentimento, sinalizando que quem chamou precisa usar um fallback.
    """
    encontrado = _REGEX_ETIQUETA_SENTIMENTO.search(texto)
    if not encontrado:
        return texto.strip(), None

    sentimento = encontrado.group(1).lower()
    resposta_limpa = _REGEX_ETIQUETA_SENTIMENTO.sub("", texto).strip()
    return resposta_limpa, sentimento


def responder_paciente(conversa_id: int, mensagem_paciente: str, mensagens_anteriores: list):
    """
    Funcao principal do agente. Recebe a mensagem nova do paciente e o
    historico da conversa, e devolve uma tupla (resposta_texto, sentimento).

    O sentimento vem embutido na mesma resposta do modelo (etiqueta ao
    final do texto), evitando uma segunda chamada de API so pra
    classificar - se por algum motivo a etiqueta nao vier, sentimento
    volta como None e quem chamar essa funcao deve aplicar um fallback.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.4,
    )

    tool_agendamento = criar_tool_agendamento(conversa_id)
    llm_com_tools = llm.bind_tools([tool_agendamento])

    mensagens = [SystemMessage(content=montar_prompt_sistema())]
    mensagens += montar_historico_mensagens(mensagens_anteriores)
    mensagens.append(HumanMessage(content=mensagem_paciente))

    resposta = llm_com_tools.invoke(mensagens)

    # se o gemini decidiu chamar a tool de agendamento, precisamos executar
    # a tool de verdade e mandar o resultado de volta pra ele formular a
    # resposta final em texto natural pro paciente
    if resposta.tool_calls:
        mensagens.append(resposta)

        for chamada in resposta.tool_calls:
            resultado_tool = tool_agendamento.invoke(chamada["args"])
            mensagens.append(
                ToolMessage(content=str(resultado_tool), tool_call_id=chamada["id"])
            )

        resposta_final = llm_com_tools.invoke(mensagens)
        texto_bruto = extrair_texto(resposta_final.content)
    else:
        texto_bruto = extrair_texto(resposta.content)

    resposta_texto, sentimento = separar_resposta_e_sentimento(texto_bruto)
    return resposta_texto, sentimento