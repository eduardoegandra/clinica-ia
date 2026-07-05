# Clínica Vida Plena — Teste Prático IA Full Stack

Aplicação de atendimento via chat com um agente de IA para uma clínica
fictícia (Clínica Vida Plena). O agente responde dúvidas dos pacientes
com base numa base de conhecimento cadastrada no banco de dados, e é
capaz de agendar consultas através de uma ferramenta (tool) integrada,
respeitando as regras de horário da clínica. Internamente, cada
interação do paciente é avaliada como satisfeito, neutro ou insatisfeito
— essa avaliação não é exibida ao paciente.

## Tecnologias utilizadas

- **Backend:** FastAPI (Python)
- **Banco de dados:** PostgreSQL (via Docker)
- **IA:** LangChain + Google Gemini (`gemini-3.1-flash-lite`)
- **Frontend:** React + Vite + Tailwind CSS
- **Acesso ao banco:** psycopg2 (SQL puro, sem ORM)

## Pré-requisitos

Antes de rodar o projeto, é preciso ter instalado:

- [Python 3.11+](https://www.python.org/downloads/)
- [Node.js 18+](https://nodejs.org/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Uma chave de API do Google Gemini, gerada gratuitamente em
  [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

## Instalação e execução

### 1. Clonar o repositório

```
git clone https://github.com/eduardoegandra/clinica-ia.git
cd clinica-ia
```

### 2. Subir o banco de dados (PostgreSQL via Docker)

Na raiz do projeto:

```
docker compose up -d
```

Isso cria o container do PostgreSQL já com as tabelas do `db/tabelas.sql`
criadas automaticamente na primeira inicialização.

Para popular a base de conhecimento da clínica com dados de exemplo:

```
docker cp db/seed.sql clinica-ia-db:/seed.sql
docker exec -it clinica-ia-db psql -U clinica -d clinica_ia -f /seed.sql
```

### 3. Configurar e rodar o backend

```
cd backend
python -m venv venv
venv\Scripts\activate        # no Windows (PowerShell)
pip install -r requirements.txt
```

Cria um arquivo `.env` dentro da pasta `backend` (use `.env.example` como
referência) com o seguinte conteúdo:

```
DB_HOST=127.0.0.1
DB_PORT=5433
DB_NAME=clinica_ia
DB_USER=clinica
DB_PASSWORD=clinica123
GOOGLE_API_KEY=sua_chave_do_gemini_aqui
```

Depois, sobe a API:

```
uvicorn app.main:app --reload
```

A API estará disponível em `http://127.0.0.1:8000`, com documentação
interativa (Swagger) em `http://127.0.0.1:8000/docs`.

### 4. Configurar e rodar o frontend

Em outro terminal, a partir da raiz do projeto:

```
cd frontend
npm install
npm run dev
```

A interface estará disponível em `http://localhost:5173`.

## Estrutura de pastas

```
clinica-ia/
├── backend/
│   ├── app/
│   │   ├── main.py              # ponto de entrada da API
│   │   ├── db.py                # conexao com o PostgreSQL
│   │   ├── conteudo.py          # CRUD de Conteudo
│   │   ├── conversa.py          # CRUD de Conversa
│   │   ├── mensagem.py          # CRUD de Mensagem
│   │   ├── chat.py              # endpoint principal do chat
│   │   ├── agente.py            # agente de IA (LangChain + Gemini)
│   │   ├── agendamento.py       # tool agendar_horario
│   │   ├── base_conhecimento.py # leitura da base de conhecimento
│   │   └── sentimento.py        # avaliacao de sentimento (heuristica local)
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── src/
│       ├── pages/
│       │   ├── Chat.jsx
│       │   ├── Conteudos.jsx
│       │   ├── Conversas.jsx
│       │   └── Mensagens.jsx
│       ├── components/
│       │   └── Navbar.jsx
│       └── services/
│           └── api.js
├── db/
│   ├── tabelas.sql              # script de criacao das tabelas
│   └── seed.sql                 # dados de exemplo da clinica
└── docker-compose.yml
```

## Principais decisões técnicas

- **Sem ORM:** todo acesso ao banco é feito com SQL puro via `psycopg2`,
  conforme permitido/esperado pelo teste.
- **Base de conhecimento no banco:** as informações que o agente usa
  para responder (horário, especialidades, médicos etc.) ficam
  cadastradas na tabela `conteudo`, reaproveitando o próprio CRUD de
  Conteúdo — qualquer alteração feita por lá já é refletida nas
  próximas respostas do agente, sem precisar reiniciar nada.
- **Function calling nativo do LangChain:** o agente decide sozinho
  quando chamar a ferramenta `agendar_horario`, com base no prompt e nos
  dados que o paciente já forneceu na conversa.
- **Avaliação de sentimento via heurística local:** em vez de fazer uma
  segunda chamada ao Gemini só para classificar o sentimento da
  mensagem, essa análise é feita localmente por contagem de
  palavras-chave em português. Isso reduz o número de chamadas de API
  por mensagem, o custo e a latência, sem impactar a qualidade das
  respostas mostradas ao paciente (a avaliação é só interna).
- **Tabelas extras (`avaliacao` e `agendamento`):** não fazem parte do
  MER original pedido no PDF, mas foram necessárias para persistir a
  avaliação de sentimento de cada mensagem e o resultado de cada
  tentativa de agendamento, respectivamente.

## Observações

- O agendamento só é permitido de segunda a sexta-feira, das 09:00 às
  18:00, conforme especificado no teste.
- A avaliação de sentimento (satisfeito/neutro/insatisfeito) é salva no
  banco de dados, mas nunca é exibida ao paciente.