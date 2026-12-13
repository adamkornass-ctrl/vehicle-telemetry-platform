from playwright.sync_api import Page, expect

from e2e.conftest import BASE_URL


def test_docs_page_lists_endpoints(page: Page):
    page.goto(f"{BASE_URL}/docs")
    expect(page).to_have_title("Vehicle Telemetry Platform - Swagger UI")
    expect(page.get_by_text("/vehicles/{vin}/latest").first).to_be_visible()
