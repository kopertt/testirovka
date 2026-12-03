from urllib.parse import urlparse

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

USERNAME = "tomsmith"
PASSWORD = "SuperSecretPassword!"
ADD_PAGE = "/add_remove_elements/"


@pytest.fixture
def browser(driver):
    driver.implicitly_wait(5)
    return driver


def submit_credentials(
    browser, wait, username, password, password_locator=(By.ID, "password")
):
    browser.find_element(By.ID, "username").send_keys(username)
    password_input = browser.find_element(*password_locator)
    password_input.send_keys(password)
    submit = browser.find_element(By.CSS_SELECTOR, "button[type='submit']")
    submit.click()
    wait.until(EC.staleness_of(submit))


def test_login_opens_secure_area(browser, base_url, wait):
    browser.get(f"{base_url}/login")

    submit_credentials(browser, wait, USERNAME, PASSWORD)

    assert (
        "You logged into a secure area!"
        in browser.find_element(By.ID, "flash").text
    )
    assert urlparse(browser.current_url).path == "/secure"


def test_wrong_password_displays_error(browser, base_url, wait):
    browser.get(f"{base_url}/login")

    submit_credentials(
        browser, wait, USERNAME, "bad-password", (By.NAME, "password")
    )

    assert urlparse(browser.current_url).path == "/login"
    assert (
        "Your password is invalid!"
        in browser.find_element(By.ID, "flash").text
    )


def test_empty_fields_display_username_error(browser, base_url, wait):
    browser.get(f"{base_url}/login")

    submit_credentials(browser, wait, "", "")

    message = browser.find_element(By.CLASS_NAME, "flash")
    assert message.is_displayed()
    assert "Your username is invalid!" in message.text


def test_logout_returns_to_login_page(browser, base_url, wait):
    browser.get(f"{base_url}/login")
    submit_credentials(browser, wait, USERNAME, PASSWORD)

    browser.find_element(By.LINK_TEXT, "Logout").click()

    wait.until(EC.url_to_be(f"{base_url}/login"))
    assert urlparse(browser.current_url).path == "/login"
    assert (
        "You logged out of the secure area!"
        in browser.find_element(By.ID, "flash").text
    )


@pytest.mark.parametrize(
    ("index", "initial"), [(0, False), (1, True)], ids=["first", "second"]
)
def test_checkbox_can_be_checked_and_unchecked(
    browser, base_url, index, initial
):
    browser.get(f"{base_url}/checkboxes")
    checkbox = browser.find_elements(By.TAG_NAME, "input")[index]
    assert checkbox.is_selected() is initial

    checkbox.click()
    assert checkbox.is_selected() is (not initial)
    checkbox.click()
    assert checkbox.is_selected() is initial


def test_add_element_creates_delete_button(browser, base_url):
    browser.get(f"{base_url}{ADD_PAGE}")

    browser.find_element(By.TAG_NAME, "button").click()

    # Limit the lookup to the container populated by the Add Element button.
    delete_button = browser.find_element(By.CSS_SELECTOR, "#elements button")
    assert delete_button.text == "Delete"
    assert delete_button.is_displayed()
    assert delete_button.is_enabled()


def test_delete_removes_added_element(browser, base_url):
    browser.get(f"{base_url}{ADD_PAGE}")
    browser.find_element(By.TAG_NAME, "button").click()

    # Match the generated button label inside its container.
    browser.find_element(
        By.XPATH, '//*[@id="elements"]/button[normalize-space()="Delete"]'
    ).click()

    assert browser.find_element(By.ID, "elements").text == ""


def test_add_element_count_matches_number_of_clicks(browser, base_url):
    browser.get(base_url)
    browser.find_element(By.PARTIAL_LINK_TEXT, "Add/Remove").click()
    add_button = browser.find_element(By.TAG_NAME, "button")

    for _ in range(3):
        add_button.click()

    # Count only generated buttons and ignore the Add Element trigger.
    buttons = browser.find_elements(By.CSS_SELECTOR, "#elements button")
    assert len(buttons) == 3
    assert all(button.text == "Delete" for button in buttons)
