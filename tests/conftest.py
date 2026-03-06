import pytest

from data.constants import BASE_URL
from api.user_client import UserClient
from api.ingredients_client import IngredientsClient


@pytest.fixture
def base_url() -> str:
    return BASE_URL


@pytest.fixture
def cleanup_users(base_url):
    client = UserClient(base_url)
    tokens = []
    credentials = []

    def _register_for_cleanup(*, access_token=None, email=None, password=None):
        if access_token:
            tokens.append(access_token)
        elif email and password:
            credentials.append((email, password))

    yield _register_for_cleanup

    for token in tokens:
        try:
            client.delete_user(token)
        except Exception:
            pass

    for email, password in credentials:
        try:
            login_resp = client.login({"email": email, "password": password})
            if login_resp.status_code == 200:
                access_token = login_resp.json().get("accessToken")
                if access_token:
                    client.delete_user(access_token)
        except Exception:
            pass


@pytest.fixture
def registered_user(base_url, cleanup_users):
    from helpers.user_factory import build_new_user_payload

    client = UserClient(base_url)
    payload = build_new_user_payload()

    resp = client.register(payload)
    assert resp.status_code == 200

    body = resp.json()
    access_token = body.get("accessToken")
    cleanup_users(access_token=access_token)

    return payload


@pytest.fixture
def ingredient_ids(base_url):
    client = IngredientsClient(base_url)
    resp = client.get_ingredients()
    assert resp.status_code == 200

    return [item["_id"] for item in resp.json()["data"]]

