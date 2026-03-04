import allure
import pytest

from api.user_client import UserClient
from helpers.user_factory import build_new_user_payload
from helpers.cleanup import safe_delete_user
from data.payload_templates import USER_MISSING_FIELD_CASES


@allure.epic("Stellar Burgers API")
@allure.feature("Создание пользователя")
class TestUserCreate:
    @allure.title("Можно создать уникального пользователя: 200 и success=true")
    def test_register_unique_user_success(self, base_url):
        client = UserClient(base_url)
        payload = build_new_user_payload()

        resp = client.register(payload)

        assert resp.status_code == 200
        body = resp.json()
        assert body.get("success") is True
        assert "accessToken" in body
        assert "refreshToken" in body
        assert body["user"]["email"] == payload["email"]
        assert body["user"]["name"] == payload["name"]

        safe_delete_user(client, body.get("accessToken"))

    @allure.title("Нельзя создать пользователя, который уже зарегистрирован: 403 и сообщение User already exists")
    def test_register_existing_user_returns_error(self, base_url):
        client = UserClient(base_url)
        payload = build_new_user_payload()

        resp1 = client.register(payload)
        assert resp1.status_code == 200
        token = resp1.json().get("accessToken")

        resp2 = client.register(payload)
        assert resp2.status_code == 403
        assert resp2.json().get("success") is False
        assert resp2.json().get("message") == "User already exists"

        safe_delete_user(client, token)

    @allure.title("Нельзя создать пользователя без обязательного поля: 403 и сообщение о required fields")
    @pytest.mark.parametrize("missing_field, bad_payload", USER_MISSING_FIELD_CASES)
    def test_register_missing_required_field_returns_error(self, base_url, missing_field, bad_payload):
        client = UserClient(base_url)

        valid = build_new_user_payload()
        valid.update(bad_payload)
        valid.pop(missing_field, None)

        resp = client.register(valid)

        assert resp.status_code == 403
        body = resp.json()
        assert body.get("success") is False
        assert body.get("message") == "Email, password and name are required fields"
