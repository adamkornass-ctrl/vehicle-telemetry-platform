import os

import pytest

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="session")
def api(playwright):
    context = playwright.request.new_context(base_url=BASE_URL)
    yield context
    context.dispose()
