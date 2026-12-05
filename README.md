# FastAPI

API REST em FastAPI para gerenciamento de tarefas, com cadastro de usuários.

> 🚧 **Projeto em fase inicial.** Por enquanto existe o CRUD de usuários com persistência em banco de dados. Autenticação e o gerenciamento de tarefas estão no [Roadmap](#roadmap).

## O que já funciona

- Criar, listar, atualizar e remover usuários em banco SQLAlchemy.
- Migrar o banco de dados com Alembic.
- Paginar a lista de usuários pelos parâmetros `limit` e `offset`.
- Impedir o cadastro de `username` ou `email` já utilizados.
- Retornar erro de conflito ao atualizar um usuário com dados duplicados.
- Validação dos dados com Pydantic, incluindo formato de e-mail.
- A senha não é devolvida nas respostas.
- Documentação interativa gerada automaticamente (Swagger UI e ReDoc).

## Tecnologias

Python 3.14+, FastAPI, SQLAlchemy, Alembic, Pydantic, Poetry, pytest, Ruff e Taskipy.

## Como rodar

Requisitos: Python 3.14+ e [Poetry](https://python-poetry.org/).

```bash
poetry install
poetry run alembic upgrade head
poetry run task run
```

A API sobe em <http://127.0.0.1:8000>. A documentação fica em `/docs` (Swagger) e `/redoc`.
Por padrão, o projeto usa SQLite no arquivo `database.db`. Para usar outro banco,
defina `DATABASE_URL` no arquivo `.env` antes de executar as migrações.

## Endpoints

| Método   | Rota               | Descrição           | Sucesso | Erros    |
| -------- | ------------------ | ------------------- | ------- | -------- |
| `GET`    | `/`                | Boas-vindas         | 200     | —        |
| `POST`   | `/users/`          | Cria usuário        | 201     | 409, 422 |
| `GET`    | `/users/`          | Lista usuários      | 200     | 422      |
| `PUT`    | `/users/{user_id}` | Atualiza usuário    | 200     | 404, 409, 422 |
| `DELETE` | `/users/{user_id}` | Remove usuário      | 200     | 404      |

Exemplo:

```bash
curl -X POST http://127.0.0.1:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "email": "alice@example.com", "password": "secret"}'
```

Exemplo de listagem com paginação:

```bash
curl "http://127.0.0.1:8000/users/?limit=10&offset=0"
```

## Testes e qualidade de código

```bash
poetry run task test     # lint + pytest com cobertura
poetry run task lint     # ruff check
poetry run task format   # ruff check --fix + ruff format
```

Os testes cobrem a raiz da API, criação, listagem, atualização e remoção de usuários,
usuários não encontrados, conflitos de integridade e os campos de data do banco.

## Limitações atuais

- A senha é guardada sem hash.
- Não há autenticação: qualquer pessoa pode editar ou apagar qualquer usuário.
- Não há tarefas associadas aos usuários.
- Ainda não há Docker, PostgreSQL ou pipeline de CI/CD.

## Roadmap

**Dados**
- [x] Banco de dados com SQLAlchemy
- [x] Migrações com Alembic
- [x] Impedir `username` duplicados
- [x] Impedir `email` duplicados na criação e informar conflito na atualização

**Autenticação**
- [ ] Hash de senha
- [ ] Login com JWT
- [ ] Cada usuário só altera e apaga a própria conta
- [ ] Autenticação mais robusta (por exemplo, renovação de token)

**Tarefas**
- [ ] CRUD de tarefas ligado ao usuário logado
- [ ] Filtros e paginação na listagem

**Arquitetura**
- [ ] Reorganizar o projeto em módulos e routers
- [ ] Tornar a aplicação assíncrona (FastAPI e SQLAlchemy)

**Infraestrutura**
- [ ] Docker e PostgreSQL
- [ ] Testes automatizados na integração contínua (GitHub Actions)
- [ ] Deploy no Fly.io
