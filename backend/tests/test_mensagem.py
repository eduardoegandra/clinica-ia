from fastapi import FastAPI
from fastapi.testclient import TestClient
import app.mensagem as mensagem_module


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
    app.include_router(mensagem_module.router)
    return TestClient(app)


def test_criar_mensagem_sucesso(monkeypatch):
    fake_cursor = FakeCursor(fetchone_results=[
        (1,),  # conversa existe
        (10, "paciente", "Oi", "2026-07-05 10:00:00", 1),  # mensagem criada
    ])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(mensagem_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.post("/mensagem/", json={
        "remetente": "paciente",
        "texto": "Oi",
        "conversa_id": 1
    })

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 10
    assert data["texto"] == "Oi"
    assert data["conversa_id"] == 1


def test_criar_mensagem_conversa_inexistente(monkeypatch):
    fake_cursor = FakeCursor(fetchone_results=[None])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(mensagem_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.post("/mensagem/", json={
        "remetente": "paciente",
        "texto": "Oi",
        "conversa_id": 999
    })

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversa nao encontrada"


def test_listar_mensagens_sem_filtro(monkeypatch):
    fake_cursor = FakeCursor(fetchall_result=[
        (1, "paciente", "Oi", "2026-07-05 10:00:00", 1),
        (2, "agente", "Olá", "2026-07-05 10:00:05", 1),
    ])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(mensagem_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.get("/mensagem/")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["texto"] == "Oi"
    assert data[1]["texto"] == "Olá"


def test_listar_mensagens_com_filtro(monkeypatch):
    fake_cursor = FakeCursor(fetchall_result=[
        (1, "paciente", "Mensagem filtrada", "2026-07-05 10:00:00", 2),
    ])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(mensagem_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.get("/mensagem/?conversa_id=2")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["conversa_id"] == 2
    assert data[0]["texto"] == "Mensagem filtrada"