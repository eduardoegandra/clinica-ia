import re
import unicodedata

# heuristica local baseada em palavras-chave, sem chamada de API. Optamos por
# isso em vez de usar o Gemini para essa classificacao porque: (1) e uma
# tarefa simples o suficiente para nao precisar de um LLM, (2) elimina uma
# chamada de API por mensagem, reduzindo custo, latencia e risco de estourar
# cota, e (3) essa avaliacao e so interna/de bastidor, entao nao afeta a
# qualidade das respostas mostradas ao paciente.

PALAVRAS_POSITIVAS = {
    "obrigado", "obrigada", "otimo", "otima", "excelente", "adorei",
    "maravilhoso", "maravilhosa", "perfeito", "perfeita", "gentil",
    "eficiente", "rapido", "rapida", "gostei", "sucesso", "confirmado",
    "resolvido", "agradeco", "parabens", "top", "show", "gratidao",
    "satisfeito", "satisfeita", "feliz", "bom", "boa", "legal",
}

PALAVRAS_NEGATIVAS = {
    "absurdo", "pessimo", "pessima", "ruim", "horrivel", "demora",
    "demorado", "demorada", "lento", "lenta", "insatisfeito",
    "insatisfeita", "problema", "reclamacao", "raiva", "irritado",
    "irritada", "cancelar", "cancelamento", "decepcionado", "decepcionada",
    "nunca", "ninguem", "erro", "falha", "dificil", "chateado",
    "chateada", "frustrado", "frustrada", "revoltado", "revoltada",
    "descaso", "incompetente", "grosseiro", "grosseira", "pior",
}


def _normalizar(texto: str) -> str:
    """Remove acentos e deixa tudo minusculo, pra comparar palavras sem
    se importar com maiuscula/minuscula ou acentuacao."""
    texto = texto.lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto


def avaliar_sentimento(mensagem: str) -> str:
    """
    Classifica o sentimento de uma mensagem do paciente como satisfeito,
    neutro ou insatisfeito, usando contagem de palavras-chave. Essa
    avaliacao e interna, nunca e mostrada pro paciente (conforme pede o
    PDF do teste).
    """
    texto_normalizado = _normalizar(mensagem)
    palavras = re.findall(r"\b\w+\b", texto_normalizado)

    pontos_positivos = sum(1 for p in palavras if p in PALAVRAS_POSITIVAS)
    pontos_negativos = sum(1 for p in palavras if p in PALAVRAS_NEGATIVAS)

    # pontuacao de exclamacao reforca o sentimento ja detectado, mas nao
    # decide sozinha (uma mensagem neutra com "!" continua neutra)
    if "!" in mensagem:
        if pontos_positivos > pontos_negativos:
            pontos_positivos += 1
        elif pontos_negativos > pontos_positivos:
            pontos_negativos += 1

    if pontos_positivos > pontos_negativos:
        return "satisfeito"
    if pontos_negativos > pontos_positivos:
        return "insatisfeito"
    return "neutro"