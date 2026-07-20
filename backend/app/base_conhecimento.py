from app.db import get_connection, release_connection


def buscar_base_conhecimento():
    """
    Busca todos os conteudos cadastrados no banco (tabela conteudo) e monta
    um texto unico com todas as informacoes da clinica. Esse texto vai ser
    usado como contexto no prompt do agente de IA.

    Como a base de conhecimento eh pequena, buscamos tudo de uma vez em vez
    de fazer uma busca semantica/vetorial, que seria complexidade
    desnecessaria pra esse volume de dados.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT titulo, texto FROM conteudo ORDER BY id")
    linhas = cur.fetchall()
    cur.close()
    release_connection(conn)

    if not linhas:
        return "Nenhuma informacao cadastrada sobre a clinica ainda."

    blocos = []
    for titulo, texto in linhas:
        blocos.append(f"- {titulo}: {texto}")

    return "\n".join(blocos)