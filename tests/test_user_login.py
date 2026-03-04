import allure

from api.user_client import UserClient
from helpers.user_factory import build_new_user_payload
from helpers.cleanup import safe_delete_user


@allure.epic("Stellar Burgers API")
@allure.feature("Логин пользователя")
class TestUserLogin:
    @allure.title("Можно залогиниться под существующим пользователем: 200 и есть accessToken/refreshToken")
    def test_login_existing_user_success(self, base_url):
        client = UserClient(base_url)
        payload = build_new_user_payload()

        reg = client.register(payload)
        assert reg.status_code == 200
        access = reg.json().get("accessToken")

        login_payload = {"email": payload["email"], "password": payload["password"]}
        resp = client.login(login_payload)

        assert resp.status_code == 200
        body = resp.json()
        assert body.get("success") is True
        assert "accessToken" in body
        assert "refreshToken" in body

        safe_delete_user(client, access)

    @allure.title("Логин с неверным email/password: 401 и email or password are incorrect")
    def test_login_wrong_credentials_returns_error(self, base_url):
        client = UserClient(base_url)

        resp = client.login({"email": "no_such_user@yandex.ru", "password": "wrongpass"})

        assert resp.status_code == 401
        body = resp.json()
        assert body.get("success") is False
        assert body.get("message") == "email or password are incorrect"
        