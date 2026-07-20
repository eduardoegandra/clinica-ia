from datetime import datetime, date, time

from app.db import get_connection, release_connection


def agendar_horario(
    nome_paciente: str,
    telefone_paciente: str,
    especialidade: str,
    data_consulta: str,
    horario: str,
    conversa_id: int,
):
    """
    Tenta agendar uma consulta pro paciente. Essa funcao eh a tool que o
    agente de IA vai chamar quando o paciente pedir pra marcar uma consulta.

    Regras:
    - so permite agendamento de segunda a sexta
    - so permite horario entre 09:00 e 18:00
    - nao permite data no passado
    - nao permite dois agendamentos confirmados no mesmo dia/horario

    Parametros esperados:
    - data_consulta no formato "AAAA-MM-DD" (ex: "2026-07-10")
    - horario no formato "HH:MM" (ex: "14:30")
    """

    try:
        data_convertida = datetime.strptime(data_consulta, "%Y-%m-%d").date()
        horario_convertido = datetime.strptime(horario, "%H:%M").time()
    except ValueError:
        return {
            "status": "recusado",
            "motivo": "Data ou horario em formato invalido. Use o formato AAAA-MM-DD para data e HH:MM para horario.",
        }

    hoje = date.today()
    if data_convertida < hoje:
        return {
            "status": "recusado",
            "motivo": "Nao e possivel agendar em uma data que ja passou.",
        }

    if data_convertida.weekday() > 4:
        return {
            "status": "recusado",
            "motivo": "A clinica so agenda consultas de segunda a sexta-feira.",
        }

    inicio_expediente = time(9, 0)
    fim_expediente = time(18, 0)
    if horario_convertido < inicio_expediente or horario_convertido > fim_expediente:
        return {
            "status": "recusado",
            "motivo": "A clinica so agenda consultas entre 09:00 e 18:00.",
        }

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            SELECT id
            FROM agendamento
            WHERE data_consulta = %s
              AND horario = %s
              AND status = 'confirmado'
            """,
            (data_convertida, horario_convertido),
        )

        if cur.fetchone() is not None:
            return {
                "status": "recusado",
                "motivo": "Ja existe uma consulta confirmada nesse dia e horario. Escolha outro horario.",
            }

        cur.execute(
            """
            INSERT INTO agendamento (
                conversa_id,
                nome_paciente,
                telefone_paciente,
                especialidade,
                data_consulta,
                horario,
                status
            )
            VALUES (%s, %s, %s, %s, %s, %s, 'confirmado')
            RETURNING id
            """,
            (
                conversa_id,
                nome_paciente,
                telefone_paciente,
                especialidade,
                data_convertida,
                horario_convertido,
            ),
        )

        novo_id = cur.fetchone()[0]
        conn.commit()

        return {
            "status": "confirmado",
            "agendamento_id": novo_id,
            "mensagem": f"Consulta de {especialidade} agendada para {data_consulta} as {horario}.",
        }

    finally:
        cur.close()
        release_connection(conn)