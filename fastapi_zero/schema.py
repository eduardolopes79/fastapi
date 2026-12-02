from pydantic import BaseModel, EmailStr


class Message(BaseModel):
    message: str


class SchemaUsuario(BaseModel):
    nome_usuario: str
    email: EmailStr
    senha: str


class MostrarUsuario(BaseModel):
    nome_usuario: str
    email: EmailStr
    id: int


class UserDB(SchemaUsuario):
    id: int
