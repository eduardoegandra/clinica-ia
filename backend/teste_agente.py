from app.agente import responder_paciente

historico = []

resposta1 = responder_paciente(
    conversa_id=2,
    mensagem_paciente="Oi, quero marcar uma consulta",
    mensagens_anteriores=historico,
)
print("Agente:", resposta1)
print()

# simula que o agente ja perguntou e agora o paciente completa os dados
historico.append({"remetente": "paciente", "texto": "Oi, quero marcar uma consulta"})
historico.append({"remetente": "agente", "texto": resposta1})

resposta2 = responder_paciente(
    conversa_id=2,
    mensagem_paciente="Meu nome e Pedro Alves, meu telefone e 31912345678, quero dia 14/07/2026 as 11:00",
    mensagens_anteriores=historico,
)
print("Agente:", resposta2)