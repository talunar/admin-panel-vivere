import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.schemas import schemas
from datetime import date, datetime
from unittest.mock import MagicMock
from faker import Faker

client = TestClient(app)

fake = Faker()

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
    # birthdate и cdate/mdate в схеме User могут быть объектами datetime.date/datetime
    # но в фикстуре они строки, Pydantic их преобразует
    return schemas.User(**mock_user_data)


def test_read_user_with_mocking(mocker, mock_user_object):
    # просто чтение
    # Сохраняем мок в переменную, чтобы проверить его вызов
    mock_get_user = mocker.patch("app.service.crud.get_user", return_value=mock_user_object)

    response = client.get("/users/1")

    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"
    # Проверяем, что дата возвращается в строковом формате (JSON)
    assert response.json()["birthdate"] == "2000-01-01"
    # Проверяем, что мок был вызван
    assert mock_get_user.called


def test_delete_user_success(mocker, mock_user_object):
    # успешное удаления пользователя
    # подменяем get_user, чтобы нашелся пользователь
    mocker.patch("app.service.crud.get_user", return_value=mock_user_object)
    # подменяем delete_user, чтобы возвращалось true (успешное удаление)
    mocker.patch("app.service.crud.delete_user", return_value=True)
    response = client.delete("/users/1")
    assert response.status_code == 204
    assert response.content == b""


def test_update_user_success_with_mocking(mocker, mock_user_object):
    # тест успешного обновления
    mocker.patch("app.service.crud.get_user", return_value=mock_user_object)
    mock_update_user = mocker.patch("app.service.crud.update_user", new=MagicMock(
        return_value=schemas.User(
            id=1,
            first_name="Updated",
            last_name="User",
            email="updated@example.com",
            birthdate=date(2000, 1, 1),
            is_activate=True,
            cdate="2023-01-01T10:00:00",
            mdate="2023-01-01T10:00:00",
            user_params=None
        )
    ))
    response = client.put(
        "/users/1",
        json={"email": "updated@example.com", "first_name": "Updated"}
    )
    assert response.status_code == 200
    updated_user_data = response.json()
    assert updated_user_data["email"] == "updated@example.com"
    mock_update_user.assert_called_once()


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
            birthdate=date(2000, 1, 1),
            email=create_payload["email"],
            is_activate=True,
            cdate="2023-01-01T10:00:00",
            mdate="2023-01-01T10:00:00",
            user_params=None
        )
    ))
    response = client.post("/users/", json=create_payload)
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
            "height": 180
        }
    }
    # Мок возвращает существующего пользователя
    mocker.patch("app.service.crud.get_user_by_email", return_value=mock_user_object)

    response = client.post("/users/", json=create_payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Email уже зарегистрирован"


def test_update_user_with_table_driven_data(mocker):
    user_id_to_update = 1
    existing_user_id = 2

    # 1. Создаем фиктивных пользователей и моки для конфликта
    mock_original_user = MagicMock(id=user_id_to_update, email="original@example.com", first_name="Original",
                                   last_name="User", birthdate=date(2000, 1, 1))
    mock_conflict_user = MagicMock(id=existing_user_id, email="conflict@example.com")

    # 2. Таблица тестовых случаев (Test Cases)
    test_cases = [
        {
            "name": "успешное обновление с фейковыми данными (все поля)",
            "user_id": user_id_to_update,
            # ИСПОЛЬЗУЕМ mode='json' для корректной сериализации Pydantic-модели в JSON-совместимый словарь.
            "payload": lambda: schemas.UserUpdate(
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                email=fake.unique.email(),
                birthdate=fake.date_of_birth(minimum_age=18, maximum_age=60).isoformat(),
                gender=fake.random_element(["male", "female"]),
                user_params=schemas.UserParamsBase(weight=fake.pyfloat(min_value=50, max_value=120, right_digits=1),
                                                   height=fake.pyint(min_value=150, max_value=200)),
            ).model_dump(exclude_none=True, mode='json'),
            "mock_get_user": mock_original_user,
            "mock_get_user_by_email": None,
            "expected_status": 200,
            "expected_detail": None,
        },
        {
            "name": "успешное частичное обновление (только email)",
            "user_id": user_id_to_update,
            "payload": lambda: schemas.UserUpdate(email=fake.unique.email()).model_dump(exclude_none=True, mode='json'),
            "mock_get_user": mock_original_user,
            "mock_get_user_by_email": None,
            "expected_status": 200,
            "expected_detail": None,
        },
        {
            "name": "Ошибка: Попытка обновить несуществующего пользователя (404)",
            "user_id": 999,
            "payload": lambda: schemas.UserUpdate(first_name="NewName").model_dump(exclude_none=True, mode='json'),
            "mock_get_user": None,  # Пользователь не найден
            "mock_get_user_by_email": None,
            "expected_status": 404,
            "expected_detail": "Пользователь не найден",
        },
        {
            "name": "Конфликт: Email уже занят другим пользователем (400)",
            "user_id": user_id_to_update,  # Обновляем пользователя 1
            "payload": lambda: schemas.UserUpdate(email=mock_conflict_user.email).model_dump(exclude_none=True, mode='json'),
            "mock_get_user": mock_original_user,
            "mock_get_user_by_email": mock_conflict_user,  # Мок, возвращающий другого пользователя
            "expected_status": 400,
            "expected_detail": "Email уже зарегистрирован",
        },
        {
            "name": "Ошибка валидации: Некорректный email (422)",
            "user_id": user_id_to_update,
            "payload": lambda: {"email": "invalid-email"},
            "mock_get_user": mock_original_user,
            "mock_get_user_by_email": None,
            "expected_status": 422,
            "expected_detail": "value is not a valid email address",
        },
    ]

    # Мок для crud.update_user, который будет использоваться для всех успешных случаев
    mock_update_user = mocker.patch("app.service.crud.update_user")

    # 3. Цикл по тестовым случаям
    for case in test_cases:
        # 3.1. Установка моков перед выполнением запроса
        mocker.patch("app.service.crud.get_user", return_value=case["mock_get_user"])
        mocker.patch("app.service.crud.get_user_by_email", return_value=case["mock_get_user_by_email"])

        # 3.2. Настройка возвращаемого значения мока update_user для успешных случаев (Status 200)
        if case["expected_status"] == 200:
            payload_data = case["payload"]()
            # Создаем мок-объект, который будет возвращен после "обновления"
            updated_user_mock = schemas.User(
                id=case["user_id"],
                # Используем новые данные из payload или старые из mock_original_user
                first_name=payload_data.get("first_name", mock_original_user.first_name),
                last_name=payload_data.get("last_name", mock_original_user.last_name),
                email=payload_data.get("email", mock_original_user.email),
                birthdate=payload_data.get("birthdate", mock_original_user.birthdate),
                is_activate=True,
                cdate=datetime.now(),
                mdate=datetime.now(),
                user_params=None
            )
            mock_update_user.return_value = updated_user_mock
            mock_update_user.reset_mock()  # Сброс счетчика перед вызовом для assert_called_once

        # 4. Выполняем PUT-запрос
        request_payload = case["payload"]()
        response = client.put(f"/users/{case['user_id']}", json=request_payload)

        # 5. Проверки
        assert response.status_code == case[
            "expected_status"], f"Ошибка в кейсе '{case['name']}'. Ожидали: {case['expected_status']}, Получили: {response.status_code}, Ответ: {response.text}"

        if case["expected_status"] == 200:
            assert mock_update_user.called
            # Проверяем, что ответ API соответствует моку
            response_json = response.json()
            assert response_json["id"] == updated_user_mock.id
            assert response_json["email"] == updated_user_mock.email
            # Проверяем, что birthdate вернулся в корректном строковом формате
            assert isinstance(response_json["birthdate"], str)
        elif case["expected_status"] == 422:
            # Для 422 ошибки достаточно проверить статус
            assert case["expected_detail"] in response.text
        elif case["expected_detail"]:
            assert response.json()["detail"] == case[
                "expected_detail"], f"Неверное сообщение об ошибке для кейса '{case['name']}'"

        # Сброс мока update_user после успешных вызовов
        if case["expected_status"] == 200:
            mock_update_user.reset_mock()