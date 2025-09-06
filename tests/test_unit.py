import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.schemas import schemas
from datetime import date
from unittest.mock import MagicMock


client = TestClient(app)


@pytest.fixture
def mock_user_data():
    # фиктивные данные
    return {
        "id": 1,
        "first_name": "Test",
        "last_name": "User",
        "email": "test@example.com",
        "birthdate": "2000-01-01",
        "is_activate": True,
        "cdate": "2023-01-01T10:00:00",
        "mdate": "2023-01-01T10:00:00",
        "user_params": None,
    }


@pytest.fixture
def mock_user_object(mock_user_data):
    # для создания объекта пользователя
    return schemas.User(**mock_user_data)


# --- Тесты ---

def test_read_user_with_mocking(mocker, mock_user_object):
    # просто чтение
    mocker.patch("app.service.crud.get_user", return_value=mock_user_object)
    response = client.get("/admin/users/1")
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"
    assert mocker.patch("app.service.crud.get_user").called


def test_delete_user_success(mocker, mock_user_object):
    # успешное удаления пользователя
    # подменяем get_user, чтобы нашелся пользователь
    mocker.patch("app.service.crud.get_user", return_value=mock_user_object)
    # подменяем delete_user, чтобы возвращалось true (успешное удаление)
    mocker.patch("app.service.crud.delete_user", return_value=True)
    response = client.delete("/admin/users/1")
    assert response.status_code == 204
    assert response.content == b""


def test_delete_user_not_found(mocker):
    # удаления несуществующего пользователя
    mocker.patch("app.service.crud.get_user", return_value=None)
    response = client.delete("/admin/users/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_update_user_success_with_mocking(mocker, mock_user_object):
    # тест успешного обновления
    mocker.patch("app.service.crud.get_user", return_value=mock_user_object)
    mock_update_user = mocker.patch("app.service.crud.update_user", new=MagicMock(
        return_value=schemas.User(
            id=1,
            first_name="Updated",
            last_name="User",
            email="updated@example.com",
            birthdate="2000-01-01",
            is_activate=True,
            cdate="2023-01-01T10:00:00",
            mdate="2023-01-01T10:00:00",
            user_params=None
        )
    ))
    response = client.put(
        "/admin/users/1",
        json={"email": "updated@example.com", "first_name": "Updated"}
    )
    assert response.status_code == 200
    updated_user_data = response.json()
    assert updated_user_data["email"] == "updated@example.com"
    mock_update_user.assert_called_once()


def test_update_user_not_found_with_mocking(mocker):
    # тест с несуществующим пользователем
    mocker.patch("app.service.crud.get_user", return_value=None)
    response = client.put(
        "/admin/users/999",
        json={"email": "non_existent@example.com"}
    )
    assert response.status_code == 404
    # если 404 - тест успешно выполнен
    assert response.json() == {"detail": "User not found"}


def test_update_user_invalid_id():
   # обновления с неверным форматом ID
    response = client.put(
        "/admin/users/invalid_id",
        json={"email": "some_email@example.com"}
    )
    assert response.status_code == 422
    assert "detail" in response.json()
    # если 422 - тест успешно выполнен
    assert "Input should be a valid integer" in response.json()["detail"][0]["msg"]


def test_update_user_email_conflict_with_mocking(mocker, mock_user_object):
    # обновление с занятым email.
    mocker.patch("app.service.crud.get_user", return_value=mock_user_object)
    # пользователь с тем же email
    existing_user_with_same_email = MagicMock()
    existing_user_with_same_email.id = 2
    # мокируем проверку email в crud, чтобы вернуло другого пользователя
    mocker.patch("app.service.crud.get_user_by_email", return_value=existing_user_with_same_email)
    response = client.put(
        "/admin/users/1",
        json={"email": "existing_user@example.com"}
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Email already registered"}


def test_create_user_with_mocking(mocker):
    # создаем нового пользователя
    create_payload = {
        "first_name": "New",
        "last_name": "User",
        "birthdate": "2000-01-01",
        "email": "new_user@example.com",
        "user_params": {
            "weight": 80.0,
            "height": 180,
            "age": 30
        }
    }
    # возвращаем None, чтобы пользователя всегда не существовал
    mocker.patch("app.service.crud.get_user_by_email", return_value=None)
    # имитируем успешное создание пользователя в базе данных
    mock_create_user = mocker.patch("app.service.crud.create_user", new=MagicMock(
        return_value=schemas.User(
            id=1,
            first_name=create_payload["first_name"],
            last_name=create_payload["last_name"],
            birthdate=create_payload["birthdate"],
            email=create_payload["email"],
            is_activate=True,
            cdate="2023-01-01T10:00:00",
            mdate="2023-01-01T10:00:00",
            user_params=None
        )
    ))
    response = client.post("/admin/users/", json=create_payload)
    assert response.status_code == 201
    assert response.json()["email"] == create_payload["email"]
    mock_create_user.assert_called_once()


def test_create_user_email_conflict_with_mocking(mocker, mock_user_object):
    # создания пользователя с занятым email
    create_payload = {
        "first_name": "Conflict",
        "last_name": "User",
        "birthdate": "2000-01-01",
        "email": "test@example.com",  # Email, который уже существует
        "user_params": {
            "weight": 80.0,
            "height": 180,
            "age": 30
        }
    }
    # имитируем занятый email в БД
    mocker.patch("app.service.crud.get_user_by_email", return_value=mock_user_object)
    response = client.post("/admin/users/", json=create_payload)
    # должен упасть 400 - тест успешен
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"