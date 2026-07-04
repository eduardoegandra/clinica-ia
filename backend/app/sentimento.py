import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

# usamos temperature=0 aqui de proposito, diferente do agente principal.
# essa chamada eh so uma classificacao, nao uma conversa, entao queremos
# a resposta mais consistente e previsivel possivel, sem criatividade
llm_sentimento = ChatGoogleGenerativeAI(
    model="gemini-flash-latest",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0,
)

PROMPT_SENTIMENTO = """Voce e um classificador de sentimento. Sua unica tarefa e
ler a mensagem de um paciente de uma clinica e classificar o sentimento dele
em EXATAMENTE uma destas 3 palavras, sem nenhum texto adicional:

satisfeito
neutro
insatisfeito

Responda APENAS com uma dessas 3 palavras, em minusculo, sem pontuacao,
sem explicacao, sem nenhuma outra palavra.

Mensagem do paciente: "{mensagem}"

Sentimento:"""


def extrair_texto_resposta(conteudo):
    """
    Extrai o texto puro da resposta do modelo. Dependendo da versao do
    langchain-google-genai, o conteudo pode vir como string simples ou como
    lista de blocos (quando o modelo usa "thinking" internamente). Essa
    funcao normaliza os dois formatos possiveis.
    """
    if isinstance(conteudo, str):
        return conteudo

    if isinstance(conteudo, list):
        texto = ""
        for parte in conteudo:
            if isinstance(parte, dict) and parte.get("type") == "text":
                texto += parte["text"]
            elif isinstance(parte, str):
                texto += parte
        return texto

    return str(conteudo)


def avaliar_sentimento(mensagem: str) -> str:
    """
    Classifica o sentimento de uma mensagem do paciente como satisfeito,
    neutro ou insatisfeito. Essa avaliacao e interna, nunca e mostrada
    pro paciente (conforme pede o PDF do teste).
    """
    prompt = PROMPT_SENTIMENTO.format(mensagem=mensagem)
    resposta = llm_sentimento.invoke(prompt)
    sentimento = extrair_texto_resposta(resposta.content).strip().lower()

    # protecao: se o modelo responder algo fora do esperado (raro, mas pode
    # acontecer), assumimos "neutro" como valor seguro em vez de quebrar
    # a aplicacao ou salvar um valor invalido no banco
    valores_validos = ["satisfeito", "neutro", "insatisfeito"]
    if sentimento not in valores_validos:
        return "neutro"

    return sentimento