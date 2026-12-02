from playwright.sync_api import expect


def add(page, *texts):
    box = page.get_by_role("textbox", name="New todo")
    for text in texts:
        box.fill(text)
        box.press("Enter")


def test_add_check_and_delete(app_page):
    add(app_page, "Buy milk", "Feed cat")
    expect(app_page.get_by_text("2 of 2 left")).to_be_visible()
    expect(app_page.get_by_role("textbox", name="New todo")).to_have_value("")

    app_page.get_by_role("checkbox", name="Buy milk").check()
    expect(app_page.get_by_text("1 of 2 left")).to_be_visible()

    app_page.get_by_role("button", name="Delete Buy milk").click()
    expect(app_page.get_by_role("checkbox")).to_have_count(1)


def test_filter_active_and_done(app_page):
    add(app_page, "Buy milk", "Feed cat")
    app_page.get_by_role("checkbox", name="Feed cat").check()

    app_page.get_by_role("button", name="Show").click()
    app_page.get_by_role("option", name="Active").click()
    expect(app_page.get_by_role("checkbox")).to_have_count(1)
    expect(app_page.get_by_role("checkbox", name="Buy milk")).to_be_visible()

    app_page.get_by_role("button", name="Show").click()
    app_page.get_by_role("option", name="Done").click()
    expect(app_page.get_by_role("checkbox", name="Feed cat")).to_be_visible()
    expect(app_page.get_by_role("checkbox")).to_have_count(1)
