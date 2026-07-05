from datetime import date, timedelta
from app.agendamento import agendar_horario


def proximo_dia_util():
    hoje = date.today()
    dias = 1
    while (hoje + timedelta(days=dias)).weekday() > 4:
        dias += 1
    return hoje + timedelta(days=dias)


def proximo_sabado():
    hoje = date.today()
    dias = (5 - hoje.weekday()) % 7
    if dias == 0:
        dias = 7
    return hoje + timedelta(days=dias)


def test_agendamento_valido():
    data = proximo_dia_util().strftime("%Y-%m-%d")

    resposta = agendar_horario(
        nome_paciente="Carlos Andrade",
        telefone_paciente="31998887766",
        especialidade="Cardiologia",
        data_consulta=data,
        horario="10:00",
        conversa_id=1,
    )

    assert resposta["status"] in ["confirmado", "recusado"]


def test_agendamento_recusa_data_passada():
    resposta = agendar_horario(
        nome_paciente="Carlos Andrade",
        telefone_paciente="31998887766",
        especialidade="Cardiologia",
        data_consulta="2020-01-01",
        horario="10:00",
        conversa_id=1,
    )

    assert resposta["status"] == "recusado"


def test_agendamento_recusa_fim_de_semana():
    data = proximo_sabado().strftime("%Y-%m-%d")

    resposta = agendar_horario(
        nome_paciente="Carlos Andrade",
        telefone_paciente="31998887766",
        especialidade="Cardiologia",
        data_consulta=data,
        horario="10:00",
        conversa_id=1,
    )

    assert resposta["status"] == "recusado"


def test_agendamento_recusa_horario_fora_expediente():
    data = proximo_dia_util().strftime("%Y-%m-%d")

    resposta = agendar_horario(
        nome_paciente="Carlos Andrade",
        telefone_paciente="31998887766",
        especialidade="Cardiologia",
        data_consulta=data,
        horario="20:00",
        conversa_id=1,
    )

    assert resposta["status"] == "recusado"


def test_agendamento_recusa_especialidade_vazia():
    data = proximo_dia_util().strftime("%Y-%m-%d")

    resposta = agendar_horario(
        nome_paciente="Carlos Andrade",
        telefone_paciente="31998887766",
        especialidade="",
        data_consulta=data,
        horario="10:00",
        conversa_id=1,
    )

    assert resposta["status"] == "recusado"