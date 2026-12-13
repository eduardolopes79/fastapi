import asyncio
import sys
from http import HTTPStatus

from fastapi import FastAPI

from fastapi_zero.routers import auth, todos, users
from fastapi_zero.schema import Message

if sys.platform == 'win32':  # pragma: no cover
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

app = FastAPI()

app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(users.router)


@app.get('/', response_model=Message, status_code=HTTPStatus.OK)
async def read_root():
    return {'message': 'Olá Mundo!'}
