from fastapi import FastAPI
from fastapi.testclient import TestClient
import app.conteudo as conteudo_module


class FakeCursor:
    def __init__(self, fetchone_results=None, fetchall_result=None):
        self.fetchone_results = fetchone_results or []
        self.fetchall_result = fetchall_result or []
        self.executed = []
        self.index = 0

    def execute(self, query, params=None):
        self.executed.append((query, params))

    def fetchone(self):
        if self.index < len(self.fetchone_results):
            resultado = self.fetchone_results[self.index]
            self.index += 1
            return resultado
        return None

    def fetchall(self):
        return self.fetchall_result

    def close(self):
        pass


class FakeConnection:
    def __init__(self, cursor):
        self._cursor = cursor
        self.committed = False

    def cursor(self):
        return self._cursor

    def commit(self):
        self.committed = True

    def close(self):
        pass


def criar_client():
    app = FastAPI()
    app.include_router(conteudo_module.router)
    return TestClient(app)


def test_criar_conteudo(monkeypatch):
    fake_cursor = FakeCursor(fetchone_results=[
        (1, "Horário", "Funcionamento", "Segunda a sexta, 09:00 às 18:00", "2026-07-05 10:00:00")
    ])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conteudo_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.post("/conteudo/", json={
        "titulo": "Horário",
        "descricao": "Funcionamento",
        "texto": "Segunda a sexta, 09:00 às 18:00"
    })

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["titulo"] == "Horário"
    assert data["descricao"] == "Funcionamento"


def test_listar_conteudos(monkeypatch):
    fake_cursor = FakeCursor(fetchall_result=[
        (1, "Horário", "Funcionamento", "Segunda a sexta", "2026-07-05 10:00:00"),
        (2, "Especialidades", "Áreas atendidas", "Cardiologia", "2026-07-05 11:00:00"),
    ])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conteudo_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.get("/conteudo/")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["titulo"] == "Horário"
    assert data[1]["titulo"] == "Especialidades"


def test_alterar_conteudo_sucesso(monkeypatch):
    fake_cursor = FakeCursor(fetchone_results=[
        (1,),  # conteúdo existe
        (1, "Horário Atualizado", "Nova descrição", "Novo texto", "2026-07-05 10:00:00")
    ])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conteudo_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.put("/conteudo/1", json={
        "titulo": "Horário Atualizado",
        "descricao": "Nova descrição",
        "texto": "Novo texto"
    })

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["titulo"] == "Horário Atualizado"
    assert data["texto"] == "Novo texto"


def test_alterar_conteudo_inexistente(monkeypatch):
    fake_cursor = FakeCursor(fetchone_results=[None])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conteudo_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.put("/conteudo/999", json={
        "titulo": "Teste",
        "descricao": "Teste",
        "texto": "Teste"
    })

    assert response.status_code == 404
    assert response.json()["detail"] == "Conteudo nao encontrado"


def test_excluir_conteudo_sucesso(monkeypatch):
    fake_cursor = FakeCursor(fetchone_results=[
        (1,)  # conteúdo existe
    ])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conteudo_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.delete("/conteudo/1")

    assert response.status_code == 200
    assert response.json()["mensagem"] == "Conteudo excluido com sucesso"


def test_excluir_conteudo_inexistente(monkeypatch):
    fake_cursor = FakeCursor(fetchone_results=[None])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conteudo_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.delete("/conteudo/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Conteudo nao encontrado"