from fastapi.testclient import TestClient
from app.main import app
import app.chat as chat_module

client = TestClient(app)


def test_chat_retorna_200(monkeypatch):
    def fake_responder_paciente(conversa_id, mensagem_paciente, mensagens_anteriores):
        return "Olá! Como posso ajudar?"

    monkeypatch.setattr(chat_module, "responder_paciente", fake_responder_paciente)

    response = client.post("/chat/", json={
        "mensagem": "oi",
        "conversa_id": None
    })

    assert response.status_code == 200

    data = response.json()
    assert "conversa_id" in data
    assert "resposta" in data


def test_chat_retorna_resposta_mockada(monkeypatch):
    def fake_responder_paciente(conversa_id, mensagem_paciente, mensagens_anteriores):
        return "Resposta de teste"

    monkeypatch.setattr(chat_module, "responder_paciente", fake_responder_paciente)

    response = client.post("/chat/", json={
        "mensagem": "teste",
        "conversa_id": None
    })

    assert response.status_code == 200
    assert response.json()["resposta"] == "Resposta de teste"