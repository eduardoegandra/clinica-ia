-- Teste Prático IA Full Stack - Estágio
-- Script de criação das tabelas (PostgreSQL)
-- Autor: Eduardo

-- Tabela conteudo: guarda os conteudos da base de conhecimento da clinica
-- (horario de funcionamento, especialidades, medicos, dados pra agendamento etc)
-- essa base e o que o agente de IA vai ler pra responder o paciente
CREATE TABLE conteudo (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(255) NOT NULL,
    descricao TEXT,
    texto TEXT NOT NULL,
    data_criacao TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Tabela conversa: representa uma sessao de chat entre o paciente e o agente
-- agendamentos guarda uma lista (array JSON) de tentativas de agendamento
-- feitas nessa conversa - cada item tem nome, telefone, especialidade, data,
-- horario e status (confirmado/recusado). Usamos JSONB em vez de uma tabela
-- separada para nao criar mais uma tabela alem das 3 pedidas no MER do PDF,
-- e isso permite varios agendamentos na mesma conversa.
CREATE TABLE conversa (
    id SERIAL PRIMARY KEY,
    data_criacao TIMESTAMP NOT NULL DEFAULT NOW(),
    agendamentos JSONB NOT NULL DEFAULT '[]'::jsonb
);

-- Tabela mensagem: cada mensagem trocada dentro de uma conversa
-- remetente guarda se quem mandou foi o "paciente" ou o "agente"
-- 1 conversa tem N mensagens (FK conversa_id)
-- sentimento guarda a avaliacao interna feita pelo agente sobre a mensagem
-- do paciente (satisfeito/neutro/insatisfeito). Nao aparece pro paciente,
-- e fica nulo em mensagens do proprio agente.
CREATE TABLE mensagem (
    id SERIAL PRIMARY KEY,
    remetente VARCHAR(20) NOT NULL,
    texto TEXT NOT NULL,
    data_criacao TIMESTAMP NOT NULL DEFAULT NOW(),
    conversa_id INTEGER NOT NULL,
    sentimento VARCHAR(20),
    CONSTRAINT fk_mensagem_conversa
        FOREIGN KEY (conversa_id) REFERENCES conversa(id) ON DELETE CASCADE,
    CONSTRAINT chk_mensagem_sentimento
        CHECK (sentimento IS NULL OR sentimento IN ('satisfeito', 'neutro', 'insatisfeito'))
);

-- indice pra deixar as buscas por conversa mais rapidas
CREATE INDEX idx_mensagem_conversa ON mensagem(conversa_id);