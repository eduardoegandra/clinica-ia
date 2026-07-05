from fastapi import FastAPI
from fastapi.testclient import TestClient
import app.conversa as conversa_module


class FakeCursor:
    def __init__(self, fetchone_result=None, fetchall_result=None):
        self.fetchone_result = fetchone_result
        self.fetchall_result = fetchall_result or []
        self.executed = []

    def execute(self, query, params=None):
        self.executed.append((query, params))

    def fetchone(self):
        return self.fetchone_result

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
    app.include_router(conversa_module.router)
    return TestClient(app)


def test_criar_conversa(monkeypatch):
    fake_cursor = FakeCursor(fetchone_result=(1, "2026-07-05 10:00:00"))
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conversa_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.post("/conversa/")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert "data_criacao" in data


def test_listar_conversas(monkeypatch):
    fake_cursor = FakeCursor(fetchall_result=[
        (1, "2026-07-05 10:00:00"),
        (2, "2026-07-05 11:00:00"),
    ])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conversa_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.get("/conversa/")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["id"] == 1
    assert data[1]["id"] == 2


def test_excluir_conversa_sucesso(monkeypatch):
    class FakeCursorDelete:
        def __init__(self):
            self.calls = 0

        def execute(self, query, params=None):
            pass

        def fetchone(self):
            self.calls += 1
            if self.calls == 1:
                return (1,)
            return None

        def close(self):
            pass

    fake_cursor = FakeCursorDelete()
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conversa_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.delete("/conversa/1")

    assert response.status_code == 200
    assert response.json()["mensagem"] == "Conversa excluida com sucesso"


def test_excluir_conversa_inexistente(monkeypatch):
    fake_cursor = FakeCursor(fetchone_result=None)
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(conversa_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.delete("/conversa/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversa nao encontrada"