from app.db import get_connection, release_connection


def buscar_base_conhecimento() -> list[dict]:
    """
    Busca os conteudos cadastrados no banco e devolve uma lista de
    dicionarios no formato esperado pelo agente:

    [
        {"titulo": "Convenios", "texto": "Aceitamos ..."},
        {"titulo": "Endereco", "texto": "Rua ..."},
    ]
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            SELECT titulo, texto
            FROM conteudo
            ORDER BY id
            """
        )

        linhas = cur.fetchall()

        resultado = []
        for linha in linhas:
            titulo = (linha[0] or "").strip()
            texto = (linha[1] or "").strip()

            if not texto:
                continue

            resultado.append(
                {
                    "titulo": titulo if titulo else "Conteudo sem titulo",
                    "texto": texto,
                }
            )

        return resultado

    finally:
        cur.close()
        release_connection(conn)