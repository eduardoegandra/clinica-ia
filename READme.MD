# Clínica Vida Plena — Teste Prático IA Full Stack

Aplicação de atendimento via chat com um agente de IA para uma clínica fictícia
(Clínica Vida Plena). O agente responde dúvidas dos pacientes com base em uma
base de conhecimento cadastrada no banco de dados e também é capaz de agendar
consultas por meio de uma tool integrada, respeitando as regras de funcionamento
da clínica. Internamente, cada interação do paciente é avaliada como satisfeito,
neutro ou insatisfeito, sem que essa classificação seja exibida ao usuário final.

## Tecnologias utilizadas

- **Backend:** FastAPI (Python)
- **Banco de dados:** PostgreSQL (via Docker)
- **IA:** LangChain + Google Gemini (`gemini-3.1-flash-lite`)
- **Frontend:** React + Vite + Tailwind CSS
- **Acesso ao banco:** psycopg2 (SQL puro, sem ORM)

## Funcionalidades

- Chat com agente de IA para atendimento da clínica.
- Respostas baseadas na base de conhecimento armazenada no banco.
- Agendamento de consultas com validação de data, horário e conflito.
- CRUD de conteúdos, conversas e mensagens.
- Avaliação interna de sentimento das mensagens do paciente.
- Listagem de agendamentos gerados pelo agente.

## Pré-requisitos

Antes de rodar o projeto, é preciso ter instalado:

- [Python 3.11+](https://www.python.org/downloads/)
- [Node.js 18+](https://nodejs.org/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Uma chave de API do Google Gemini, gerada gratuitamente em
  [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

## Instalação e execução

### 1. Clonar o repositório

```bash
git clone https://github.com/eduardoegandra/clinica-ia.git
cd clinica-ia
```

### 2. Subir o banco de dados

Na raiz do projeto:

```bash
docker compose up -d
```

Isso cria o container do PostgreSQL já com as tabelas do `db/tabelas.sql`
na primeira inicialização.

Para popular a base com dados de exemplo:

```bash
docker cp db/seed.sql clinica-ia-db:/seed.sql
docker exec -it clinica-ia-db psql -U clinica -d clinica_ia -f /seed.sql
```

### 3. Configurar e rodar o backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Crie um arquivo `.env` dentro da pasta `backend` com base no `.env.example`:

```env
DB_HOST=127.0.0.1
DB_PORT=5433
DB_NAME=clinica_ia
DB_USER=clinica
DB_PASSWORD=clinica123
GOOGLE_API_KEY=sua_chave_do_gemini_aqui
```

Depois, execute a API:

```bash
uvicorn app.main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000` e a documentação interativa em
`http://127.0.0.1:8000/docs`.

### 4. Configurar e rodar o frontend

Em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

A interface ficará disponível em `http://localhost:5173`.

## Testes

Para executar os testes automatizados do backend:

```bash
cd backend
pytest -v
```

Para verificar a cobertura:

```bash
pytest --cov=app --cov-report=term-missing
```

## Estrutura de pastas

```text
clinica-ia/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── db.py
│   │   ├── conteudo.py
│   │   ├── conversa.py
│   │   ├── mensagem.py
│   │   ├── chat.py
│   │   ├── agente.py
│   │   ├── agendamento.py
│   │   ├── agendamento_routes.py
│   │   ├── base_conhecimento.py
│   │   └── sentimento.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── src/
│       ├── pages/
│       ├── components/
│       └── services/
├── db/
│   ├── tabelas.sql
│   └── seed.sql
└── docker-compose.yml
```

## Principais decisões técnicas

- **Sem ORM:** todo acesso ao banco é feito com SQL puro via `psycopg2`.
- **Base de conhecimento no banco:** as respostas do agente usam dados da tabela
  `conteudo`, permitindo atualização dinâmica sem reiniciar a aplicação.
- **Tool de agendamento integrada ao agente:** o modelo decide quando chamar a
  função de agendamento a partir das informações fornecidas pelo paciente.
- **Avaliação de sentimento local:** a classificação de sentimento é feita por
  heurística local, reduzindo custo e latência por mensagem.
- **Extensão do modelo de dados:** além das entidades mínimas do enunciado,
  foram adicionadas tabelas auxiliares para persistir avaliações internas e
  registros de agendamento.

