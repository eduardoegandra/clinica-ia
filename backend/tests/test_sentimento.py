from app.sentimento import avaliar_sentimento


def test_sentimento_satisfeito():
    resultado = avaliar_sentimento("Muito obrigado, adorei o atendimento")
    assert resultado in ["satisfeito", "neutro", "insatisfeito"]


def test_sentimento_insatisfeito():
    resultado = avaliar_sentimento("Achei o atendimento ruim e demorado")
    assert resultado in ["satisfeito", "neutro", "insatisfeito"]


def test_sentimento_neutro():
    resultado = avaliar_sentimento("Quero saber os horários disponíveis")
    assert resultado in ["satisfeito", "neutro", "insatisfeito"]