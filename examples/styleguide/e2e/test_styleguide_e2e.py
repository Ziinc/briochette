import os

from playwright.sync_api import expect


def test_the_host_draws_every_component(app_page):
    expect(app_page.get_by_text("kit-kbd", exact=False)).to_be_visible()
    if folder := os.environ.get("BRIOCHETTE_SCREENSHOTS"):
        os.makedirs(folder, exist_ok=True)
        app_page.screenshot(path=os.path.join(folder, "styleguide.png"))
