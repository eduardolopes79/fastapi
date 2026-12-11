# FastAPI Zero

API REST de gerenciamento de usuários, construída com FastAPI, SQLAlchemy e
autenticação JWT.

> Projeto em desenvolvimento. O escopo atual cobre cadastro e autenticação;
> o gerenciamento de tarefas e a implantação estão entre os próximos passos.

## Sobre o projeto

O objetivo é construir, passo a passo, uma API para cadastro e gerenciamento
de usuários. O projeto exercita conceitos comuns de desenvolvimento backend:
rotas HTTP, validação de dados, persistência relacional, migrações,
autenticação, autorização e testes automatizados.

## Funcionalidades implementadas

- Cadastro de usuários com validação de e-mail; senhas são armazenadas com
  hash Argon2.
- Login com e-mail e senha, com emissão de token JWT.
- Listagem paginada de usuários, disponível para clientes autenticados, com
  `limit` e `offset`.
- Atualização e exclusão restritas à própria conta autenticada.
- Rejeição de nomes de usuário e e-mails duplicados.
- Persistência com SQLAlchemy e evolução do esquema por migrações Alembic.
- Documentação interativa da API em Swagger UI e ReDoc.

## Tecnologias

| Área | Ferramentas |
| --- | --- |
| Linguagem e API | Python 3.14+, FastAPI |
| Validação e configuração | Pydantic, pydantic-settings |
| Banco de dados | SQLAlchemy assíncrono, SQLite com aiosqlite, Alembic |
| Segurança | JWT (PyJWT), hash de senha Argon2 (pwdlib) |
| Desenvolvimento | Poetry, pytest, pytest-cov, Ruff, Taskipy |

## Como rodar

Requisitos: Python 3.14+ e [Poetry](https://python-poetry.org/).

```bash
poetry install
poetry run python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Crie um arquivo `.env` na raiz do projeto antes de executar as migrações:

```dotenv
DATABASE_URL=sqlite+aiosqlite:///./database.db
SECRET_KEY=cole-aqui-a-chave-gerada
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Substitua `SECRET_KEY` pelo valor gerado pelo comando acima. O arquivo `.env`
é ignorado pelo Git; não o versione.

Depois, aplique as migrações e inicie a API:

```bash
poetry run alembic upgrade head
poetry run task run
```

A API sobe em <http://127.0.0.1:8000>. A documentação fica em `/docs`
(Swagger UI) e `/redoc`.

Para usar outro banco, configure em `DATABASE_URL` uma URL com o driver
assíncrono correspondente.

## Autenticação

1. Crie uma conta com `POST /users/`.
2. Faça login em `POST /auth/token`, enviando um formulário
   `application/x-www-form-urlencoded`. O campo OAuth2 `username` deve conter o
   e-mail cadastrado; `password` recebe a senha.
3. Use o valor de `access_token` retornado no cabeçalho
   `Authorization: Bearer <access_token>` nas rotas protegidas.

O algoritmo e o tempo de expiração são configurados por `ALGORITHM` e
`ACCESS_TOKEN_EXPIRE_MINUTES`. Use uma chave forte em `SECRET_KEY`; em produção,
forneça as configurações por variáveis de ambiente e mantenha os segredos fora
do controle de versão.

Exemplo de login:

```bash
curl -X POST http://127.0.0.1:8000/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice@example.com&password=secret"
```

Exemplo de listagem autenticada:

```bash
curl "http://127.0.0.1:8000/users/?limit=10&offset=0" \
  -H "Authorization: Bearer <access_token>"
```

## Endpoints

| Método | Rota | Descrição | Autenticação | Respostas principais |
| --- | --- | --- | --- | --- |
| `GET` | `/` | Boas-vindas | Não | 200 |
| `POST` | `/users/` | Cria usuário | Não | 201, 409, 422 |
| `POST` | `/auth/token` | Gera token de acesso | Não | 200, 401, 422 |
| `GET` | `/users/` | Lista usuários (`limit=10`, `offset=0` por padrão) | Bearer token | 200, 401, 422 |
| `PUT` | `/users/{user_id}` | Atualiza o próprio usuário | Bearer token | 200, 401, 403, 409, 422 |
| `DELETE` | `/users/{user_id}` | Exclui o próprio usuário | Bearer token | 200, 401, 403, 404 |

O token só permite atualizar ou excluir o usuário cujo ID corresponde ao
usuário autenticado. Para atualização, um ID diferente retorna `403 Forbidden`.
Na exclusão, um ID inexistente retorna `404 Not Found`; um ID existente que
pertence a outro usuário retorna `403 Forbidden`.

## Estrutura do projeto

```text
fastapi_zero/
├── routers/
│   ├── auth.py       # Login e emissão de tokens
│   └── users.py      # Rotas de cadastro e gerenciamento de usuários
├── app.py            # Aplicação FastAPI e registro dos routers
├── database.py       # Engine e sessões SQLAlchemy
├── models.py         # Modelos persistidos no banco
├── schema.py         # Schemas e validação com Pydantic
├── security.py       # Hash de senha e operações com JWT
└── settings.py       # Configurações carregadas do ambiente
migrations/           # Migrações Alembic
tests/                # Testes automatizados
```

## Testes e qualidade de código

O comando de testes executa o lint e a suíte com cobertura:

```bash
poetry run task test
poetry run task lint
poetry run task format
```

Para gerar ou atualizar o relatório HTML de cobertura:

```bash
poetry run coverage html
```

Abra `htmlcov/index.html` para consultar o relatório.

## Estado atual

O projeto está na etapa de usuários e autenticação. As rotas e o acesso ao
banco usam operações assíncronas com SQLAlchemy e SQLite via aiosqlite. Ainda
não há rotas para tarefas. Containers, integração contínua e deploy também
estão planejados, não implementados.

## Roadmap

- [ ] Criar tarefas associadas ao usuário autenticado, com operações para
  cadastrar, listar, atualizar e excluir.
- [ ] Restringir o acesso às tarefas ao usuário proprietário.
- [ ] Adicionar filtros e paginação à listagem de tarefas.
- [ ] Aprimorar a autenticação com renovação de tokens e cobertura de cenários
  de erro.
- [ ] Adicionar Docker e suporte a PostgreSQL.
- [ ] Automatizar testes e verificações de qualidade em um pipeline de CI.
- [ ] Preparar e documentar o deploy da aplicação.
