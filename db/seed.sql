-- Popula a base de conhecimento da Clinica Vida Plena
-- Esses conteudos sao o que o agente de IA vai ler pra responder o paciente

INSERT INTO conteudo (titulo, descricao, texto) VALUES
(
    'Horario de funcionamento',
    'Dias e horarios que a clinica atende',
    'A Clinica Vida Plena funciona de segunda a sexta-feira, das 08:00 as 18:00. Nao ha atendimento aos sabados, domingos e feriados.'
),
(
    'Especialidades atendidas',
    'Lista de especialidades medicas disponiveis na clinica',
    'A Clinica Vida Plena atende as seguintes especialidades: Clinica Geral, Cardiologia, Dermatologia, Pediatria e Ortopedia.'
),
(
    'Medicos disponiveis',
    'Corpo clinico e especialidade de cada medico',
    'Dr. Carlos Andrade atende Clinica Geral. Dra. Fernanda Lima atende Cardiologia. Dr. Rafael Souza atende Dermatologia. Dra. Juliana Costa atende Pediatria. Dr. Marcelo Torres atende Ortopedia.'
),
(
    'Dados obrigatorios para agendamento',
    'Informacoes que o paciente precisa fornecer para marcar uma consulta',
    'Para agendar uma consulta na Clinica Vida Plena, o paciente precisa informar: nome completo, telefone de contato, dia desejado e horario desejado. Os agendamentos so podem ser feitos de segunda a sexta-feira, das 09:00 as 18:00.'
),
(
    'Endereco e contato',
    'Localizacao fisica e formas de contato da clinica',
    'A Clinica Vida Plena fica na Rua das Acacias, 450, Centro. O telefone fixo para contato e (31) 3333-4444.'
);