# FastAPI Zero

API REST assíncrona para gerenciamento de usuários e tarefas, com autenticação
JWT, persistência relacional, containers Docker e integração contínua.

## Funcionalidades

- Cadastro de usuários com validação de e-mail e senha protegida por hash
  Argon2.
- Autenticação por e-mail e senha com tokens JWT Bearer.
- Listagem paginada de usuários e restrição de atualização e exclusão à conta
  autenticada.
- CRUD de tarefas associado ao usuário autenticado.
- Filtros de tarefas por título, descrição e estado, com paginação.
- Estados disponíveis para tarefas: `draft`, `todo`, `doing`, `done` e `trash`.
- Persistência assíncrona com SQLAlchemy e migrações Alembic.
- Suporte a SQLite no desenvolvimento local e PostgreSQL em containers.
- Ambiente Docker Compose com aplicação, banco de dados e volume persistente.
- Testes isolados com PostgreSQL em Testcontainers.
- Pipeline no GitHub Actions para lint e testes em cada push ou pull request.
- Documentação interativa disponível em Swagger UI e ReDoc.

## Tecnologias

| Área | Ferramentas |
| --- | --- |
| Linguagem e API | Python 3.15, FastAPI, Uvicorn |
| Validação | Pydantic, Pydantic Settings |
| Banco de dados | SQLAlchemy assíncrono, SQLite, PostgreSQL, Alembic |
| Segurança | PyJWT, pwdlib com Argon2 |
| Testes | pytest, pytest-asyncio, factory-boy, Testcontainers |
| Qualidade | Ruff, Taskipy, pytest-cov |
| Infraestrutura | Docker, Docker Compose, GitHub Actions |

## Executando localmente

Requisitos: Python 3.15+, Poetry e Docker, quando for usar PostgreSQL.

```bash
poetry install
poetry run python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Crie um arquivo `.env` na raiz do projeto:

```dotenv
DATABASE_URL=sqlite+aiosqlite:///./database.db
SECRET_KEY=cole-aqui-a-chave-gerada
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Depois, aplique as migrações e inicie a API:

```bash
poetry run alembic upgrade head
poetry run task run
```

A API fica disponível em <http://127.0.0.1:8000>, com documentação em `/docs`
e `/redoc`.

## Executando com Docker Compose

O Compose inicia a API e o PostgreSQL, aplica as migrações pelo
`entrypoint.sh` e preserva os dados do banco no volume `pgdata`.

```bash
docker compose up --build
```

Para iniciar os serviços em segundo plano:

```bash
docker compose up -d --build
```

Para parar os serviços:

```bash
docker compose down
```

A aplicação é exposta em <http://127.0.0.1:8000>. O PostgreSQL fica exposto na
porta `5432`.

## Autenticação

1. Crie uma conta com `POST /users/`.
2. Envie as credenciais para `POST /auth/token/` como formulário
   `application/x-www-form-urlencoded`. No campo `username`, informe o e-mail.
3. Envie o `access_token` no cabeçalho:
   `Authorization: Bearer <access_token>`.

Exemplo:

```bash
curl -X POST http://127.0.0.1:8000/auth/token/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice@example.com&password=secret"
```

## Endpoints

| Método | Rota | Descrição | Autenticação |
| --- | --- | --- | --- |
| `GET` | `/` | Mensagem de boas-vindas | Não |
| `POST` | `/users/` | Cria usuário | Não |
| `POST` | `/auth/token/` | Gera token de acesso | Não |
| `GET` | `/users/` | Lista usuários com `limit` e `offset` | Bearer |
| `PUT` | `/users/{user_id}` | Atualiza o próprio usuário | Bearer |
| `DELETE` | `/users/{user_id}` | Exclui o próprio usuário | Bearer |
| `POST` | `/todos/` | Cria uma tarefa | Bearer |
| `GET` | `/todos/` | Lista tarefas do usuário autenticado | Bearer |
| `GET` | `/todos/{todo_id}` | Consulta uma tarefa do usuário | Bearer |
| `PATCH` | `/todos/{todo_id}` | Atualiza uma tarefa do usuário | Bearer |
| `DELETE` | `/todos/{todo_id}` | Exclui uma tarefa do usuário | Bearer |

A listagem de tarefas aceita `title`, `description`, `state`, `limit` e
`offset` como parâmetros de consulta. Todas as operações sobre tarefas são
limitadas aos registros do usuário autenticado.

Exemplo de criação de tarefa:

```bash
curl -X POST http://127.0.0.1:8000/todos/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Estudar FastAPI","description":"Revisar os testes","state":"todo"}'
```

## Banco de dados

No desenvolvimento local, o projeto pode usar SQLite com
`sqlite+aiosqlite:///./database.db`. Para PostgreSQL, a URL deve seguir o formato:

```dotenv
DATABASE_URL=postgresql+psycopg://app_user:app_password@localhost:5432/app_db
```

Quando o Compose estiver em uso, o host do banco é o nome do serviço
`fastzero_database`, não `localhost`:

```dotenv
DATABASE_URL=postgresql+psycopg://app_user:app_password@fastzero_database:5432/app_db
```

As alterações no esquema são gerenciadas pelo Alembic:

```bash
poetry run alembic revision --autogenerate -m "descricao"
poetry run alembic upgrade head
```

## Testes

Os testes usam um container PostgreSQL iniciado pelo Testcontainers. Portanto,
Docker deve estar ativo na máquina para executar a suíte.

```bash
poetry run task lint
poetry run task test
poetry run coverage html
```

`task test` executa o Ruff e a suíte pytest com cobertura. O relatório HTML é
gravado em `htmlcov/index.html`.

## Integração contínua

O workflow em `.github/workflows/pipeline.yml` é acionado por `push` e
`pull_request`. Ele configura o Python e o Poetry, instala as dependências,
executa o lint e roda os testes.

As configurações usadas pelo pipeline são armazenadas como Secrets no GitHub:

- `DATABASE_URL`
- `SECRET_KEY`
- `ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`

O CLI do GitHub pode adicionar todas as variáveis de um `.env`:

```bash
gh secret set -f .env
```

## Estrutura do projeto

```text
fastapi_zero/
├── fastapi_zero/
│   ├── routers/
│   │   ├── auth.py       # Login e emissão de tokens
│   │   ├── todos.py      # CRUD e filtros de tarefas
│   │   └── users.py      # CRUD de usuários
│   ├── app.py            # Aplicação FastAPI e registro dos routers
│   ├── database.py       # Engine e sessões assíncronas
│   ├── models.py         # Modelos SQLAlchemy
│   ├── schema.py         # Schemas Pydantic
│   ├── security.py       # Senhas e JWT
│   └── settings.py       # Configurações do ambiente
├── migrations/           # Migrações Alembic
├── tests/                # Testes automatizados
├── .github/workflows/    # Pipeline de CI
├── Dockerfile
├── compose.yaml
└── entrypoint.sh
```
