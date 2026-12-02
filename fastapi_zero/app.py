from http import HTTPStatus

from fastapi import FastAPI

from fastapi_zero.schema import Message, MostrarUsuario, SchemaUsuario, UserDB

app = FastAPI(title='API do Eduardo')

database = []


@app.get('/', response_model=Message, status_code=HTTPStatus.OK)
def read_root():
    return {'message': 'Olá Mundo!'}


@app.post(
    '/usuarios/', response_model=MostrarUsuario, status_code=HTTPStatus.CREATED
)
def criar_usuario(usuario: SchemaUsuario):
    usuario_with_id = UserDB(
        **usuario.model_dump(),
        id=len(database) + 1,
    )

    database.append(usuario_with_id)

    return usuario_with_id
