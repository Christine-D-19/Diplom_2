import allure
import pytest

from api.user_client import UserClient
from api.orders_client import OrdersClient
from api.ingredients_client import IngredientsClient
from helpers.user_factory import build_new_user_payload
from helpers.cleanup import safe_delete_user
from data.constants import INVALID_INGREDIENT_ID


@allure.epic("Stellar Burgers API")
@allure.feature("Создание заказа")
class TestOrders:
    @allure.title("Создание заказа с авторизацией: 200 и success=true")
    def test_create_order_with_auth_success(self, base_url):
        user_client = UserClient(base_url)
        orders_client = OrdersClient(base_url)
        ingredients_client = IngredientsClient(base_url)

        user_payload = build_new_user_payload()
        reg = user_client.register(user_payload)
        assert reg.status_code == 200
        access = reg.json()["accessToken"]

        ing = ingredients_client.get_ingredients()
        assert ing.status_code == 200
        ing_ids = [item["_id"] for item in ing.json()["data"][:2]]

        resp = orders_client.create_order(ing_ids, access_token=access)

        assert resp.status_code == 200
        body = resp.json()
        assert body.get("success") is True
        assert "order" in body and "number" in body["order"]

        safe_delete_user(user_client, access)

    @allure.title("Создание заказа без авторизации: 200 и success=true (доступно гостю)")
    def test_create_order_without_auth_success(self, base_url):
        orders_client = OrdersClient(base_url)
        ingredients_client = IngredientsClient(base_url)

        ing = ingredients_client.get_ingredients()
        assert ing.status_code == 200
        ing_ids = [item["_id"] for item in ing.json()["data"][:2]]

        resp = orders_client.create_order(ing_ids, access_token=None)

        assert resp.status_code == 200
        body = resp.json()
        assert body.get("success") is True
        assert "order" in body and "number" in body["order"]

    @allure.title("Создание заказа без ингредиентов: 400 и Ingredient ids must be provided")
    def test_create_order_without_ingredients_returns_error(self, base_url):
        orders_client = OrdersClient(base_url)

        resp = orders_client.create_order(None)

        assert resp.status_code == 400
        body = resp.json()
        assert body.get("success") is False
        assert body.get("message") == "Ingredient ids must be provided"

    @allure.title("Создание заказа с невалидным id ингредиента: возвращается ошибка (4xx/5xx)")
    def test_create_order_with_invalid_ingredient_returns_error(self, base_url):
        orders_client = OrdersClient(base_url)

        resp = orders_client.create_order([INVALID_INGREDIENT_ID])

        assert resp.status_code >= 400
        body = resp.json()
        assert body.get("success") is False

    @allure.title("Создание заказа с ингредиентами: параметризация (1 ингредиент / 2 ингредиента)")
    @pytest.mark.parametrize("count", [1, 2])
    def test_create_order_with_ingredients_parametrized(self, base_url, count):
        orders_client = OrdersClient(base_url)
        ingredients_client = IngredientsClient(base_url)

        ing = ingredients_client.get_ingredients()
        assert ing.status_code == 200
        ing_ids = [item["_id"] for item in ing.json()["data"][:count]]

        resp = orders_client.create_order(ing_ids)

        assert resp.status_code == 200
        body = resp.json()
        assert body.get("success") is True
        assert "order" in body and "number" in body["order"]
