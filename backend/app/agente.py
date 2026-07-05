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


def nome_e_valido(nome: str) -> bool:
    """
    Considera valido um nome com pelo menos duas palavras (nome + sobrenome),
    cada uma com pelo menos 2 letras. Evita aceitar so um primeiro nome.
    """
    partes = [p for p in nome.strip().split() if len(p) >= 2]
    return len(partes) >= 2


def telefone_e_valido(telefone: str) -> bool:
    """
    Considera valido um telefone brasileiro com DDD: 10 ou 11 digitos,
    e recusa numeros obviamente falsos (todos os digitos iguais, ex: 999999999).
    """
    digitos = re.sub(r"\D", "", telefone)

    if len(digitos) not in (10, 11):
        return False

    if len(set(digitos)) == 1:
        return False

    return True


def especialidade_e_valida(especialidade: str) -> bool:
    """
    Considera valida uma especialidade com pelo menos 3 letras. A validacao
    detalhada de quais especialidades a clinica realmente oferece fica a
    cargo da ferramenta de agendamento / base de conhecimento.
    """
    return bool(especialidade) and len(especialidade.strip()) >= 3


def criar_tool_agendamento(conversa_id: int):
    """
    Cria a tool agendar_horario ja amarrada a uma conversa especifica.
    Fazemos isso porque o Gemini so deve preencher os dados que o PACIENTE
    fornece (nome, telefone, especialidade, dia, horario) - o conversa_id e
    um detalhe interno do nosso sistema que o agente nao precisa saber que existe.
    """

    @tool
    def agendar_horario(
        nome_paciente: str,
        telefone_paciente: str,
        especialidade: str,
        data_consulta: str,
        horario: str,
    ) -> dict:
        """
        Tenta agendar uma consulta na clinica para o paciente.
        Use essa ferramenta somente quando o paciente ja tiver fornecido
        TODOS os dados necessarios: nome completo (nome e sobrenome),
        telefone com DDD, especialidade medica desejada, dia desejado
        (formato AAAA-MM-DD) e horario desejado (formato HH:MM), e o
        paciente ja tiver CONFIRMADO esses dados. A clinica so agenda de
        segunda a sexta-feira, das 09:00 as 18:00. Se algum dado estiver
        faltando ou parecer invalido - incluindo a especialidade nao
        informada - NAO chame essa ferramenta - primeiro peça o dado
        correto ao paciente.
        """
        if not nome_e_valido(nome_paciente):
            return {
                "sucesso": False,
                "erro": "Nome incompleto. Peça ao paciente o nome completo (nome e sobrenome)."
            }

        if not telefone_e_valido(telefone_paciente):
            return {
                "sucesso": False,
                "erro": "Telefone invalido. Peça ao paciente um telefone com DDD (10 ou 11 digitos, ex: 31999999999)."
            }

        if not especialidade_e_valida(especialidade):
            return {
                "sucesso": False,
                "erro": "Especialidade nao informada ou invalida. Peça ao paciente com qual especialidade/medico ele quer consultar."
            }

        return executar_agendamento(
            nome_paciente=nome_paciente,
            telefone_paciente=telefone_paciente,
            especialidade=especialidade,
            data_consulta=data_consulta,
            horario=horario,
            conversa_id=conversa_id,
        )

    return agendar_horario


def montar_prompt_sistema():
    """
    Monta o prompt de sistema do agente, incluindo a base de conhecimento
    da clinica lida direto do banco.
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
- Para agendar, voce precisa que o paciente informe: nome completo (nome e
sobrenome), telefone com DDD, especialidade medica desejada, dia desejado
e horario desejado.
- Se faltar algum desses dados - incluindo a especialidade - PERGUNTE ao
paciente antes de tentar agendar. NUNCA assuma ou escolha uma especialidade
por conta propria.
- Se o nome parecer incompleto (so um nome, sem sobrenome) ou o telefone
parecer invalido (poucos digitos, ou numeros repetidos como 999999999),
peça o dado correto antes de continuar.
- Se a especialidade pedida nao existir na lista de informacoes da clinica
acima, avise o paciente e mostre quais especialidades estao disponiveis.
- ANTES de chamar a ferramenta de agendamento, repita os dados coletados
(nome, telefone, especialidade, data e horario) para o paciente e peça uma
confirmação explicita (ex: "confirma esses dados?"). So chame a ferramenta
depois que o paciente confirmar.
- IMPORTANTE: voce NAO deve calcular ou adivinhar sozinho se uma data cai em
um dia da semana valido (segunda a sexta) ou se um horario esta dentro do
expediente. Esses calculos sao feitos pela propria ferramenta de agendamento,
que e confiavel. Sempre que tiver todos os dados confirmados, CHAME a
ferramenta e deixe ela validar - nunca recuse um agendamento por conta
propria antes de tentar. Se a ferramenta recusar ou apontar um erro,
explique ao paciente o motivo que ELA retornou e peça o dado corrigido,
sem adicionar suposicoes suas."""


def montar_historico_mensagens(mensagens_anteriores):
    """
    Converte o historico de mensagens salvas no banco para o formato
    de mensagens que o LangChain espera.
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
    Extrai o texto puro da resposta do modelo.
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


def responder_paciente(conversa_id: int, mensagem_paciente: str, mensagens_anteriores: list):
    """
    Funcao principal do agente. Recebe a mensagem nova do paciente e o
    historico da conversa, e devolve a resposta do agente.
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

    if resposta.tool_calls:
        mensagens.append(resposta)

        for chamada in resposta.tool_calls:
            resultado_tool = tool_agendamento.invoke(chamada["args"])
            mensagens.append(
                ToolMessage(content=str(resultado_tool), tool_call_id=chamada["id"])
            )

        resposta_final = llm_com_tools.invoke(mensagens)
        return extrair_texto(resposta_final.content)

    return extrair_texto(resposta.content)