from fastapi import FastAPI
from fastapi.testclient import TestClient
import app.agendamento_routes as agendamento_routes_module


class FakeCursor:
    def __init__(self, fetchall_result=None):
        self.fetchall_result = fetchall_result or []
        self.executed = []

    def execute(self, query, params=None):
        self.executed.append((query, params))

    def fetchall(self):
        return self.fetchall_result

    def close(self):
        pass


class FakeConnection:
    def __init__(self, cursor):
        self._cursor = cursor

    def cursor(self):
        return self._cursor

    def close(self):
        pass


def criar_client():
    app = FastAPI()
    app.include_router(agendamento_routes_module.router)
    return TestClient(app)


def test_listar_agendamentos_com_dados(monkeypatch):
    fake_cursor = FakeCursor(fetchall_result=[
        (1, 10, "Carlos Andrade", "31998887766", "2026-07-10", "10:00:00", "confirmado"),
        (2, 11, "Maria Souza", "31997776655", "2026-07-11", "14:30:00", "confirmado"),
    ])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(agendamento_routes_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.get("/agendamento/")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["id"] == 1
    assert data[0]["nome_paciente"] == "Carlos Andrade"
    assert data[0]["status"] == "confirmado"
    assert data[1]["id"] == 2


def test_listar_agendamentos_sem_dados(monkeypatch):
    fake_cursor = FakeCursor(fetchall_result=[])
    fake_conn = FakeConnection(fake_cursor)

    monkeypatch.setattr(agendamento_routes_module, "get_connection", lambda: fake_conn)

    client = criar_client()
    response = client.get("/agendamento/")

    assert response.status_code == 200
    assert response.json() == []