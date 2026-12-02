"""ReqRes /users API tests (refactored from lab 5: shared client, Allure, isolated data)."""
import allure
import pytest

from utils.data_generator import random_string


@allure.feature("API: користувачі")
@allure.story("Список користувачів")
@allure.title("GET /users?page=2 повертає сторінку користувачів")
def test_get_users_page(api):
    response = api.get("/users", params={"page": 2})
    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 2
    assert len(body["data"]) > 0
    assert all("email" in user for user in body["data"])


@allure.feature("API: користувачі")
@allure.story("Створення користувача")
@allure.title("POST /users створює користувача з унікальними даними")
def test_create_user(api):
    payload = {"name": f"qa-{random_string()}", "job": "tester"}
    response = api.post("/users", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == payload["name"]
    assert body["job"] == payload["job"]
    assert "id" in body
    assert "createdAt" in body


@allure.feature("API: користувачі")
@allure.story("Оновлення користувача")
@allure.title("{method} /users/2 оновлює поле job")
@pytest.mark.parametrize("method", ["PUT", "PATCH"])
def test_update_user(api, method):
    job = f"job-{random_string()}"
    response = api.request(method, "/users/2", json={"job": job})
    assert response.status_code == 200
    body = response.json()
    assert body["job"] == job
    assert "updatedAt" in body


@allure.feature("API: користувачі")
@allure.story("Видалення користувача")
@allure.title("DELETE /users/2 повертає 204 без тіла")
def test_delete_user(api):
    response = api.delete("/users/2")
    assert response.status_code == 204
    assert response.text == ""


@allure.feature("API: користувачі")
@allure.story("Негативні сценарії")
@allure.title("GET /users/{user_id} неіснуючого користувача повертає 404")
@pytest.mark.parametrize("user_id", [13, 2300])
def test_user_not_found(api, user_id):
    response = api.get(f"/users/{user_id}")
    assert response.status_code == 404
    assert response.json() == {}
