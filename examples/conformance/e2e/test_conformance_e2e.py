import os

import pytest
from playwright.sync_api import expect


def _shot(name):
    folder = os.environ.get("BRIOCHETTE_SCREENSHOTS")
    if not folder:
        return None
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, f"{name}.png")


def test_launcher_lists_every_program(app_page):
    expect(app_page.get_by_role("button", name="Flight Booker")).to_be_visible()
    app_page.screenshot(path=_shot("launcher"))


@pytest.fixture
def program(monkeypatch, request):
    monkeypatch.setenv("CONFORMANCE_PROGRAM", request.param)
    return request.param


@pytest.mark.parametrize("program", ["counter", "flight_booker", "crud", "timer", "login"], indirect=True)
def test_each_program_draws(program, app_page):
    first = {"counter": "Count", "flight_booker": "Book", "crud": "Create", "timer": "Reset", "login": "Sign in"}
    expect(app_page.get_by_role("button", name=first[program])).to_be_visible()
    app_page.screenshot(path=_shot(program))
    if program == "counter":
        app_page.get_by_role("button", name="Count").click()
        expect(app_page.get_by_role("textbox")).to_have_value("1")
