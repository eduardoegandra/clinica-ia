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
CREATE TABLE conversa (
    id SERIAL PRIMARY KEY,
    data_criacao TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Tabela mensagem: cada mensagem trocada dentro de uma conversa
-- remetente guarda se quem mandou foi o "paciente" ou o "agente"
-- 1 conversa tem N mensagens (FK conversa_id)
-- sentimento guarda a avaliacao interna feita pelo agente (satisfeito/
-- neutro/insatisfeito) sobre a mensagem do paciente - nao aparece pro
-- paciente, e fica nulo em mensagens do proprio agente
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

-- Tabela agendamento: guarda o resultado de quando o paciente tenta marcar
CREATE TABLE agendamento (
    id SERIAL PRIMARY KEY,
    conversa_id INTEGER NOT NULL,
    nome_paciente VARCHAR(255) NOT NULL,
    telefone_paciente VARCHAR(20) NOT NULL,
    especialidade VARCHAR(100) NOT NULL,
    data_consulta DATE NOT NULL,
    horario TIME NOT NULL,
    status VARCHAR(20) NOT NULL,
    data_criacao TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_agendamento_conversa
        FOREIGN KEY (conversa_id) REFERENCES conversa(id) ON DELETE CASCADE,
    CONSTRAINT chk_agendamento_status
        CHECK (status IN ('confirmado', 'recusado'))
);

-- indices pra deixar as buscas mais rapidas nas FKs que vao ser mais usadas
CREATE INDEX idx_mensagem_conversa ON mensagem(conversa_id);
CREATE INDEX idx_agendamento_conversa ON agendamento(conversa_id);