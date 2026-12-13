from http import HTTPStatus

import factory
import factory.fuzzy
import pytest
from pydantic import ValidationError

from fastapi_zero.models import Todo, TodoState
from fastapi_zero.schema import TodoSchema


class TodoFactory(factory.Factory):
    class Meta:
        model = Todo

    title = factory.Faker('text')
    description = factory.Faker('text')
    state = factory.fuzzy.FuzzyChoice(TodoState)
    user_id = 1


def test_create_todo(client, token):
    response = client.post(
        '/todos/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'title': 'Test todo',
            'description': 'Test todo description',
            'state': 'draft',
        }
    )

    todo = response.json()

    assert response.status_code == HTTPStatus.OK
    assert todo['id'] == 1
    assert todo['title'] == 'Test todo'
    assert todo['description'] == 'Test todo description'
    assert todo['state'] == 'draft'
    assert todo['created_at']
    assert todo['updated_at']


@pytest.mark.asyncio
async def test_list_todos_should_return_5_todos(session, client, user, token):
    expected_todos = 5
    todos = TodoFactory.create_batch(
        expected_todos,
        user_id=user.id,
        state=TodoState.todo,
    )
    session.add_all(todos)
    await session.commit()

    response = client.get(
        '/todos/',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK

    response_todos = response.json()['todos']

    assert len(response_todos) == expected_todos
    for response_todo, todo in zip(response_todos, todos, strict=True):
        assert response_todo['id'] == todo.id
        assert response_todo['title'] == todo.title
        assert response_todo['description'] == todo.description
        assert response_todo['state'] == todo.state.value
        assert response_todo['created_at']
        assert response_todo['updated_at']


@pytest.mark.asyncio
async def test_todos_pagination_should_return_5_todos(
        session, client, user, token
    ):

    expected_todos = 5
    session.add_all(
        TodoFactory.create_batch(5, user_id=user.id, title='Test todo 1')
    )
    session.add_all(
            TodoFactory.create_batch(5, user_id=user.id)
    )
    await session.commit()

    response = client.get(
         '/todos/?title=Test todo 1',
         headers={'Authorization': f'Bearer {token}'},
    )

    assert len(response.json()['todos']) == expected_todos


@pytest.mark.asyncio
async def test_todos_filter_description_should_return_5_todos(
        session, client, user, token
    ):

    expected_todos = 5
    session.add_all(
        TodoFactory.create_batch(5, user_id=user.id, description='description')
    )
    session.add_all(
            TodoFactory.create_batch(5, user_id=user.id)
    )
    await session.commit()

    response = client.get(
         '/todos/?description=description',
         headers={'Authorization': f'Bearer {token}'},
    )

    assert len(response.json()['todos']) == expected_todos


@pytest.mark.asyncio
async def test_todos_filter_state_should_return_5_todos(
        session, client, user, token
    ):

    expected_todos = 5
    session.add_all(
        TodoFactory.create_batch(5, user_id=user.id, state=TodoState.todo)
    )
    session.add_all(
        TodoFactory.create_batch(5, user_id=user.id, state=TodoState.draft)
    )
    await session.commit()

    response = client.get(
         '/todos/?state=todo',
         headers={'Authorization': f'Bearer {token}'},
    )

    assert len(response.json()['todos']) == expected_todos


@pytest.mark.asyncio
async def test_delete_todo(session, client, user, token):
    todo = TodoFactory(user_id=user.id)
    session.add(todo)
    await session.commit()

    response = client.delete(
        f'/todos/{todo.id}',
        headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Tarefa deletada.'}


@pytest.mark.asyncio
async def test_get_todo_returns_all_fields(session, client, user, token):
    todo = TodoFactory(
        user_id=user.id,
        title='Todo completo',
        description='Descrição completa',
        state=TodoState.done,
    )
    session.add(todo)
    await session.commit()
    await session.refresh(todo)

    response = client.get(
        f'/todos/{todo.id}',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'id': todo.id,
        'title': todo.title,
        'description': todo.description,
        'state': todo.state.value,
        'created_at': todo.created_at.isoformat(),
        'updated_at': todo.updated_at.isoformat(),
    }


def test_delete_todo_error(client, token):
    response = client.delete(
        f'/todos/{10}',
        headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Tarefa não encontrada.'}


@pytest.mark.asyncio
async def test_delete_other_user_todo(session, client, other_user, token):
    todo_other_user = TodoFactory(user_id=other_user.id)
    session.add(todo_other_user)
    await session.commit()

    response = client.delete(
        f'/todos/{todo_other_user.id}',
        headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Tarefa não encontrada.'}


def test_todo_state_rejects_invalid_value():
    with pytest.raises(ValidationError):
        TodoSchema.model_validate(
            {
                'title': 'Invalid state',
                'description': 'Test invalid enum',
                'state': 'invalid',
            }
        )


def test_patch_todo_error(client, token):
    response = client.patch(
        '/todos/10',
        json={},
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Tarefa não encontrada.'}


@pytest.mark.asyncio
async def test_patch_todo(session, client, user, token):
    todo = TodoFactory(user_id=user.id)

    session.add(todo)
    await session.commit()

    response = client.patch(
        f'/todos/{todo.id}',
        json={'title': 'teste!'},
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['title'] == 'teste!'


def test_todo_not_found(client, token, user, other_user):
    todo = user.id
    other_todo = other_user.id
    nonexistent_todo_id = max(todo, other_todo) + 1

    response = client.get(
        f'/todos/{nonexistent_todo_id}',
        headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Tarefa não encontrada.'}
