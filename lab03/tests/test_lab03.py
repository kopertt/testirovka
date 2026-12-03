from lab03.pages.add_remove import AddRemovePage
from lab03.pages.login import LoginPage

USERNAME = "tomsmith"
PASSWORD = "SuperSecretPassword!"


def test_login_opens_secure_area(driver, base_url, wait):
    secure = LoginPage(driver, base_url, wait).open().login(USERNAME, PASSWORD)

    assert secure.heading == "Secure Area"
    assert "You logged into a secure area!" in secure.message


def test_wrong_password_displays_error(driver, base_url, wait):
    login = (
        LoginPage(driver, base_url, wait)
        .open()
        .try_login(USERNAME, "bad-pass")
    )

    assert "Your password is invalid!" in login.message
    assert login.path == "/login"


def test_empty_fields_display_username_error(driver, base_url, wait):
    login = LoginPage(driver, base_url, wait).open().try_login("", "")

    assert "Your username is invalid!" in login.message
    assert login.path == "/login"


def test_logout_returns_to_login_page(driver, base_url, wait):
    login = (
        LoginPage(driver, base_url, wait)
        .open()
        .login(USERNAME, PASSWORD)
        .logout()
    )

    assert "You logged out of the secure area!" in login.message
    assert login.path == "/login"


def test_add_element_count_matches_number_of_clicks(driver, base_url):
    page = AddRemovePage(driver, base_url).open().add(3)

    assert page.count == 3


def test_delete_removes_last_added_element(driver, base_url):
    page = AddRemovePage(driver, base_url).open().add(3)
    assert page.count == 3

    page.remove_last()

    assert page.count == 2
