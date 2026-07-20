from datetime import datetime, date, time

from app.db import get_connection, release_connection


PREFIXO_AGENDAMENTO = "AGENDAMENTO_CONFIRMADO|"


def agendar_horario(
    nome_paciente: str,
    telefone_paciente: str,
    especialidade: str,
    data_consulta: str,
    horario: str,
    conversa_id: int,
):
    """
    Tenta agendar uma consulta usando apenas as tabelas previstas no teste.
    O agendamento confirmado eh registrado como uma mensagem tecnica na
    conversa.

    Regras:
    - so permite agendamento de segunda a sexta
    - so permite horario entre 09:00 e 18:00
    - nao permite data no passado
    - nao permite horario passado quando a data for hoje
    - nao permite dois agendamentos confirmados no mesmo dia/horario
    """

    try:
        data_convertida = datetime.strptime(data_consulta, "%Y-%m-%d").date()
        horario_convertido = datetime.strptime(horario, "%H:%M").time()
    except ValueError:
        return {
            "status": "recusado",
            "motivo": "Data ou horario em formato invalido. Use o formato AAAA-MM-DD para data e HH:MM para horario.",
        }

    agora = datetime.now()
    hoje = agora.date()
    horario_atual = agora.time().replace(second=0, microsecond=0)

    if data_convertida < hoje:
        return {
            "status": "recusado",
            "motivo": "Nao e possivel agendar em uma data que ja passou.",
        }

    if data_convertida == hoje and horario_convertido <= horario_atual:
        return {
            "status": "recusado",
            "motivo": "Nao e possivel agendar para hoje em um horario que ja passou. Escolha um horario futuro.",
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
            SELECT id, texto
            FROM mensagem
            WHERE texto LIKE %s
            """,
            (f"{PREFIXO_AGENDAMENTO}%",),
        )
        linhas = cur.fetchall()

        data_str = data_convertida.strftime("%Y-%m-%d")
        horario_str = horario_convertido.strftime("%H:%M")

        for linha in linhas:
            texto = linha[1] or ""
            if f"|data={data_str}|" in texto and f"|horario={horario_str}|" in texto:
                return {
                    "status": "recusado",
                    "motivo": "Ja existe uma consulta confirmada nesse dia e horario. Escolha outro horario.",
                }

        registro_interno = (
            f"{PREFIXO_AGENDAMENTO}"
            f"especialidade={especialidade}|"
            f"data={data_str}|"
            f"horario={horario_str}|"
            f"nome={nome_paciente}|"
            f"telefone={telefone_paciente}"
        )

        cur.execute(
            """
            INSERT INTO mensagem (conversa_id, remetente, texto)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (conversa_id, "sistema", registro_interno),
        )
        mensagem_id = cur.fetchone()[0]

        conn.commit()

        return {
            "status": "confirmado",
            "agendamento_id": mensagem_id,
            "mensagem": f"Consulta de {especialidade} agendada para {data_str} as {horario_str}.",
        }

    finally:
        cur.close()
        release_connection(conn)