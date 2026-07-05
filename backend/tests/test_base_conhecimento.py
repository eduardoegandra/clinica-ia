import app.base_conhecimento as base_module


class FakeCursor:
    def __init__(self, linhas):
        self.linhas = linhas

    def execute(self, query):
        self.query = query

    def fetchall(self):
        return self.linhas

    def close(self):
        pass


class FakeConnection:
    def __init__(self, linhas):
        self.linhas = linhas

    def cursor(self):
        return FakeCursor(self.linhas)

    def close(self):
        pass


def test_busca_base_conhecimento_com_dados(monkeypatch):
    def fake_get_connection():
        return FakeConnection([
            ("Horário", "Segunda a sexta, das 09:00 às 18:00"),
            ("Especialidades", "Cardiologia e ortopedia"),
        ])

    monkeypatch.setattr(base_module, "get_connection", fake_get_connection)

    resultado = base_module.buscar_base_conhecimento()

    assert "Horário" in resultado
    assert "09:00 às 18:00" in resultado
    assert "Cardiologia" in resultado


def test_busca_base_conhecimento_sem_dados(monkeypatch):
    def fake_get_connection():
        return FakeConnection([])

    monkeypatch.setattr(base_module, "get_connection", fake_get_connection)

    resultado = base_module.buscar_base_conhecimento()

    assert resultado == "Nenhuma informacao cadastrada sobre a clinica ainda."