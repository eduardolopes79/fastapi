# FastAPI Zero

API REST em FastAPI para cadastro e gerenciamento de usuários, com persistência
em banco de dados e autenticação por token JWT.

## Funcionalidades

- Cadastro de usuários com validação de e-mail e senha armazenada com hash.
- Login com e-mail e senha, retornando um token JWT.
- Listagem paginada de usuários para clientes autenticados.
- Atualização e exclusão permitidas somente para o usuário autenticado.
- Verificação de nomes de usuário e e-mails duplicados.
- Migrações do banco de dados com Alembic.
- Documentação interativa em Swagger UI e ReDoc.

## Tecnologias

Python 3.14+, FastAPI, SQLAlchemy, Alembic, Pydantic, Poetry, pytest, Ruff e
Taskipy.

## Como rodar

Requisitos: Python 3.14+ e [Poetry](https://python-poetry.org/).

```bash
poetry install
poetry run alembic upgrade head
poetry run task run
```

A API sobe em <http://127.0.0.1:8000>. A documentação fica em `/docs`
(Swagger UI) e `/redoc`.

Por padrão, o projeto usa SQLite no arquivo `database.db`. Para usar outro
banco, defina `DATABASE_URL` no arquivo `.env` antes de executar as migrações.

## Autenticação

1. Crie uma conta com `POST /users/`.
2. Faça login em `POST /token/`, enviando um formulário
   `application/x-www-form-urlencoded`. O campo OAuth2 `username` deve conter o
   e-mail cadastrado; `password` recebe a senha.
3. Use o valor de `access_token` retornado no cabeçalho
   `Authorization: Bearer <access_token>` nas rotas protegidas.

Os tokens são assinados com HS256 e expiram após 30 minutos. A chave de
assinatura está atualmente definida no código; configure uma chave segura por
variável de ambiente antes de usar a aplicação em produção.

Exemplo de login:

```bash
curl -X POST http://127.0.0.1:8000/token/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice@example.com&password=secret"
```

Exemplo de listagem autenticada:

```bash
curl http://127.0.0.1:8000/users/?limit=10\&offset=0 \
  -H "Authorization: Bearer <access_token>"
```

## Endpoints

| Método | Rota | Descrição | Autenticação | Respostas principais |
| --- | --- | --- | --- | --- |
| `GET` | `/` | Boas-vindas | Não | 200 |
| `POST` | `/users/` | Cria usuário | Não | 201, 409, 422 |
| `POST` | `/token/` | Gera token de acesso | Não | 200, 401, 422 |
| `GET` | `/users/` | Lista usuários (`limit`, `offset`) | Bearer token | 200, 401, 422 |
| `PUT` | `/users/{user_id}` | Atualiza o próprio usuário | Bearer token | 200, 401, 403, 409, 422 |
| `DELETE` | `/users/{user_id}` | Exclui o próprio usuário | Bearer token | 200, 401, 403 |

O token só permite atualizar ou excluir o usuário cujo ID corresponde ao
usuário autenticado. Tentar acessar outro ID retorna `403 Forbidden`.

## Testes e qualidade de código

```bash
poetry run task test
poetry run task lint
poetry run task format
```

## Limitações e próximos passos

- A chave JWT ainda está definida diretamente no código e deve ser configurada
  de forma segura para produção.
- Qualquer pessoa pode criar uma conta; a listagem retorna todos os usuários
  para qualquer cliente autenticado.
- O projeto ainda não implementa gerenciamento de tarefas.
- Ainda não há Docker, PostgreSQL ou pipeline de CI/CD.

## Roadmap

**Dados**
- [x] Banco de dados com SQLAlchemy
- [x] Migrações com Alembic
- [x] Impedir `username` e `email` duplicados

**Autenticação**
- [x] Hash de senha
- [x] Login com JWT
- [x] Restringir atualização e exclusão ao próprio usuário
- [ ] Configurar a chave JWT via ambiente
- [ ] Renovação de token

**Tarefas**
- [ ] CRUD de tarefas ligado ao usuário logado
- [ ] Filtros e paginação na listagem

**Arquitetura e infraestrutura**
- [ ] Reorganizar o projeto em módulos e routers
- [ ] Tornar a aplicação assíncrona (FastAPI e SQLAlchemy)
- [ ] Docker e PostgreSQL
- [ ] Testes automatizados na integração contínua (GitHub Actions)
- [ ] Deploy no Fly.io
