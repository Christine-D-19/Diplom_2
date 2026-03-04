import pytest
from data.constants import BASE_URL


@pytest.fixture
def base_url() -> str:
    return BASE_URL
