import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.schemas import schemas
from datetime import date
from unittest.mock import MagicMock
from faker import Faker
import datetime


client = TestClient(app)

# Создаем экземпляр Faker для генерации фейковых данных
fake = Faker()


def generate_fake_user_data() -> schemas.UserCreate:
    """Генерирует фейковые данные для схемы UserCreate."""
    return schemas.UserCreate(
        first_name=fake.first_name(),
        last_name=fake.last_name(),
        birthdate=fake.date_of_birth(),
        email=fake.email(),
        gender=fake.random_element(elements=('male', 'female', 'other')),
        user_params=schemas.UserParamsBase(
            weight=round(fake.pyfloat(left_digits=2, right_digits=1), 1),
            height=fake.pyint(min_value=150, max_value=200)
        )
    )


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
    response = client.get("/users/1")
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"
    assert mocker.patch("app.service.crud.get_user").called


def test_delete_user_success(mocker, mock_user_object):
    # успешное удаления пользователя
    # подменяем get_user, чтобы нашелся пользователь
    mocker.patch("app.service.crud.get_user", return_value=mock_user_object)
    # подменяем delete_user, чтобы возвращалось true (успешное удаление)
    mocker.patch("app.service.crud.delete_user", return_value=True)
    response = client.delete("/users/1")
    assert response.status_code == 204
    assert response.content == b""


def test_delete_user_not_found(mocker):
    # удаления несуществующего пользователя
    mocker.patch("app.service.crud.get_user", return_value=None)
    response = client.delete("/users/999")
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


def test_update_user_not_found_with_mocking(mocker):
    # тест с несуществующим пользователем
    mocker.patch("app.service.crud.get_user", return_value=None)
    response = client.put(
        "/users/999",
        json={"email": "non_existent@example.com"}
    )
    assert response.status_code == 404
    # если 404 - тест успешно выполнен
    assert response.json() == {"detail": "User not found"}


def test_update_user_invalid_id():
   # обновления с неверным форматом ID
    response = client.put(
        "/users/invalid_id",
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
        "/users/1",
        json={"email": "existing_user@example.com"}
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Email уже зарегистрирован"}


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
            "height": 180,
            "age": 30
        }
    }
    # имитируем занятый email в БД
    mocker.patch("app.service.crud.get_user_by_email", return_value=mock_user_object)
    response = client.post("/users/", json=create_payload)
    # должен упасть 400 - тест успешен
    assert response.status_code == 400
    assert response.json()["detail"] == "Email уже зарегистрирован"


def test_create_user_with_fake_data(mocker):
    # Тест создания пользователя с фейковыми данными
    # Генерируем фейковые данные для запроса
    create_payload = generate_fake_user_data()
    mocker.patch("app.service.crud.get_user_by_email", return_value=None)
    mock_create_user = mocker.patch(
        "app.service.crud.create_user",
        return_value=schemas.User(
            id=1,
            first_name=create_payload.first_name,
            last_name=create_payload.last_name,
            birthdate=create_payload.birthdate,
            email=create_payload.email,
            is_activate=True,
            cdate=datetime.datetime.now(),
            mdate=datetime.datetime.now(),
            user_params=None
        )
    )

    response = client.post("/users/", content=create_payload.model_dump_json(), headers={"Content-Type": "application/json"})
    # Проверяем, что запрос прошел успешно (код 201)
    assert response.status_code == 201
    # Проверяем, что email в ответе совпадает с отправленным
    assert response.json()["email"] == create_payload.email
    # Проверяем, что функция create_user была вызвана один раз
    mock_create_user.assert_called_once()


def test_update_user_with_table_driven_data(mocker):
    # Табличный тест
    # Создаем фиктивного пользователя для обновления
    mock_original_user = MagicMock()
    mock_original_user.id = 1
    mock_original_user.email = "original@example.com"

    # Определяем таблицу тестовых случаев
    test_cases = [
        {
            "name": "успешное обновление с фейковыми данными",
            "user_id": 1,
            "payload": lambda: schemas.UserUpdate(first_name=fake.first_name(), last_name=fake.last_name(),
                                                  email=fake.email()),
            "mock_get_user": mock_original_user,
            "mock_get_user_by_email": None,  # Нет конфликта
            "expected_status": 200,
            "expected_detail": None,
        },
        {
            "name": "неудачное обновление из-за неверного email",
            "user_id": 1,
            "payload": lambda: {"email": "invalid-email"},  # Некорректный email
            "mock_get_user": mock_original_user,
            "mock_get_user_by_email": None,
            "expected_status": 422,
            "expected_detail": "value is not a valid email address",
        },
    ]

    for case in test_cases:
        # Устанавливаем моки для каждого тестового случая
        mocker.patch("app.service.crud.get_user", return_value=case["mock_get_user"])
        mocker.patch("app.service.crud.get_user_by_email", return_value=case["mock_get_user_by_email"])

        # Мокируем update_user только для успешных случаев
        if case["expected_status"] == 200:
            mocker.patch(
                "app.service.crud.update_user",
                return_value=schemas.User(
                    id=case["user_id"],
                    first_name=case["payload"]().first_name,
                    last_name=case["payload"]().last_name,
                    email=case["payload"]().email,
                    birthdate=date(2000, 1, 1),
                    is_activate=True,
                    cdate=datetime.datetime.now(),
                    mdate=datetime.datetime.now(),
                    user_params=None
                )
            )

        # Отправляем PUT-запрос, используя данные из таблицы
        payload_data = case["payload"]()
        if isinstance(payload_data, schemas.UserUpdate):
            json_payload = payload_data.model_dump()
        else:
            json_payload = payload_data

        response = client.put(f"/users/{case['user_id']}", json=json_payload)

        # Проверяем статус-код
        assert response.status_code == case[
            "expected_status"], f"Тест '{case['name']}' провален: ожидался статус {case['expected_status']}, получен {response.status_code}"

        # Проверяем детали, если они ожидаются
        if case["expected_detail"]:
            assert case["expected_detail"] in str(response.json()[
                                                      "detail"]), f"Тест '{case['name']}' провален: ожидалось '{case['expected_detail']}', получено '{response.json()['detail']}'"
