from fastapi import APIRouter
from app.db import get_connection, release_connection

router = APIRouter(prefix="/agendamento", tags=["Agendamento"])


# rota extra, so leitura - nao fazia parte do CRUD exigido pelo PDF,
# criada para visualizar os agendamentos gerados pela tool do agente
@router.get("/")
def listar_agendamentos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, conversa_id, nome_paciente, telefone_paciente,
               data_consulta, horario, status
        FROM agendamento
        ORDER BY id DESC
        """
    )
    linhas = cur.fetchall()
    cur.close()
    release_connection(conn)

    resultado = []
    for linha in linhas:
        resultado.append(
            {
                "id": linha[0],
                "conversa_id": linha[1],
                "nome_paciente": linha[2],
                "telefone_paciente": linha[3],
                "data_consulta": str(linha[4]),
                "horario": str(linha[5]),
                "status": linha[6],
            }
        )
    return resultado