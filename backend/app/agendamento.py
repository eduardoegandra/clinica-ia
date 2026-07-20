import json
import uuid
from datetime import datetime, time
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
    agente de IA chama quando o paciente pede para marcar uma consulta.

    Os agendamentos sao guardados dentro da coluna JSONB "agendamentos" da
    propria tabela conversa (uma lista de objetos), em vez de uma tabela
    separada - assim evitamos criar mais uma tabela alem das 3 pedidas no
    MER do PDF (Conteudo, Conversa, Mensagem), e ainda suportamos varios
    agendamentos na mesma conversa.

    Regras (conforme o PDF do teste):
    - so permite agendamento de segunda a sexta
    - so permite horario entre 09:00 e 18:00
    - nao permite data no passado
    - nao permite horario passado quando a data for hoje
    - nao permite dois agendamentos confirmados no mesmo dia/horario
      (verificado em TODAS as conversas, nao so na atual)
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

    if data_convertida < hoje:
        return {
            "status": "recusado",
            "motivo": "Nao e possivel agendar em uma data que ja passou.",
        }

    if data_convertida == hoje and horario_convertido <= agora.time().replace(second=0, microsecond=0):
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

    data_str = data_convertida.strftime("%Y-%m-%d")
    horario_str = horario_convertido.strftime("%H:%M")

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            SELECT 1
            FROM conversa c, jsonb_array_elements(c.agendamentos) AS ag
            WHERE ag->>'data_consulta' = %s
              AND ag->>'horario' = %s
              AND ag->>'status' = 'confirmado'
            LIMIT 1
            """,
            (data_str, horario_str),
        )
        if cur.fetchone() is not None:
            return {
                "status": "recusado",
                "motivo": "Ja existe uma consulta confirmada nesse dia e horario. Escolha outro horario.",
            }

        novo_agendamento = {
            "id": str(uuid.uuid4()),
            "nome_paciente": nome_paciente,
            "telefone_paciente": telefone_paciente,
            "especialidade": especialidade,
            "data_consulta": data_str,
            "horario": horario_str,
            "status": "confirmado",
            "data_criacao": agora.isoformat(),
        }

        cur.execute(
            """
            UPDATE conversa
            SET agendamentos = agendamentos || %s::jsonb
            WHERE id = %s
            """,
            (json.dumps([novo_agendamento]), conversa_id),
        )
        conn.commit()

        return {
            "status": "confirmado",
            "agendamento_id": novo_agendamento["id"],
            "mensagem": f"Consulta de {especialidade} agendada para {data_str} as {horario_str}.",
        }

    finally:
        cur.close()
        release_connection(conn)