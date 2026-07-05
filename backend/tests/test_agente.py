import app.agente as agente_module


def test_nome_e_valido():
    assert agente_module.nome_e_valido("Carlos Andrade") is True
    assert agente_module.nome_e_valido("Carlos") is False


def test_telefone_e_valido():
    assert agente_module.telefone_e_valido("31998887766") is True
    assert agente_module.telefone_e_valido("999999999") is False
    assert agente_module.telefone_e_valido("11111111111") is False


def test_especialidade_e_valida():
    assert agente_module.especialidade_e_valida("Cardiologia") is True
    assert agente_module.especialidade_e_valida("") is False
    assert agente_module.especialidade_e_valida("ab") is False


def test_montar_prompt_sistema(monkeypatch):
    def fake_buscar_base_conhecimento():
        return "- Horário: Segunda a sexta, das 09:00 às 18:00"

    monkeypatch.setattr(agente_module, "buscar_base_conhecimento", fake_buscar_base_conhecimento)

    prompt = agente_module.montar_prompt_sistema()

    assert "Clinica Vida Plena" in prompt
    assert "09:00 às 18:00" in prompt
    assert "nome completo" in prompt.lower()


def test_montar_historico_mensagens():
    mensagens = [
        {"remetente": "paciente", "texto": "Oi"},
        {"remetente": "agente", "texto": "Olá, como posso ajudar?"},
    ]

    historico = agente_module.montar_historico_mensagens(mensagens)

    assert len(historico) == 2


def test_extrair_texto_string():
    assert agente_module.extrair_texto("texto simples") == "texto simples"


def test_extrair_texto_lista():
    conteudo = [
        {"type": "text", "text": "Olá "},
        {"type": "text", "text": "mundo"},
    ]

    assert agente_module.extrair_texto(conteudo) == "Olá mundo"


def test_criar_tool_agendamento_recusa_nome_invalido():
    tool_agendamento = agente_module.criar_tool_agendamento(conversa_id=1)

    resposta = tool_agendamento.invoke({
        "nome_paciente": "Carlos",
        "telefone_paciente": "31998887766",
        "especialidade": "Cardiologia",
        "data_consulta": "2026-07-10",
        "horario": "10:00",
    })

    assert resposta["sucesso"] is False
    assert "Nome incompleto" in resposta["erro"]


def test_criar_tool_agendamento_recusa_telefone_invalido():
    tool_agendamento = agente_module.criar_tool_agendamento(conversa_id=1)

    resposta = tool_agendamento.invoke({
        "nome_paciente": "Carlos Andrade",
        "telefone_paciente": "999999999",
        "especialidade": "Cardiologia",
        "data_consulta": "2026-07-10",
        "horario": "10:00",
    })

    assert resposta["sucesso"] is False
    assert "Telefone invalido" in resposta["erro"]


def test_criar_tool_agendamento_recusa_especialidade_invalida():
    tool_agendamento = agente_module.criar_tool_agendamento(conversa_id=1)

    resposta = tool_agendamento.invoke({
        "nome_paciente": "Carlos Andrade",
        "telefone_paciente": "31998887766",
        "especialidade": "",
        "data_consulta": "2026-07-10",
        "horario": "10:00",
    })

    assert resposta["sucesso"] is False
    assert "Especialidade" in resposta["erro"]


def test_criar_tool_agendamento_chama_funcao_real(monkeypatch):
    def fake_executar_agendamento(**kwargs):
        return {
            "status": "confirmado",
            "mensagem": "Consulta agendada com sucesso."
        }

    monkeypatch.setattr(agente_module, "executar_agendamento", fake_executar_agendamento)

    tool_agendamento = agente_module.criar_tool_agendamento(conversa_id=1)

    resposta = tool_agendamento.invoke({
        "nome_paciente": "Carlos Andrade",
        "telefone_paciente": "31998887766",
        "especialidade": "Cardiologia",
        "data_consulta": "2026-07-10",
        "horario": "10:00",
    })

    assert resposta["status"] == "confirmado"


def test_responder_paciente_sem_tool(monkeypatch):
    def fake_buscar_base_conhecimento():
        return "- Horário: Segunda a sexta"

    monkeypatch.setattr(agente_module, "buscar_base_conhecimento", fake_buscar_base_conhecimento)

    class FakeResposta:
        def __init__(self):
            self.content = "Olá! Como posso ajudar?"
            self.tool_calls = []

    class FakeLLMComTools:
        def invoke(self, mensagens):
            return FakeResposta()

    class FakeLLM:
        def __init__(self, *args, **kwargs):
            pass

        def bind_tools(self, tools):
            return FakeLLMComTools()

    monkeypatch.setattr(agente_module, "ChatGoogleGenerativeAI", FakeLLM)

    resposta = agente_module.responder_paciente(
        conversa_id=1,
        mensagem_paciente="Oi",
        mensagens_anteriores=[]
    )

    assert resposta == "Olá! Como posso ajudar?"