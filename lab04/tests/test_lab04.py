import pytest
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

USERNAME = "tomsmith"
PASSWORD = "SuperSecretPassword!"
USERNAME_FIELD = (By.ID, "username")
PASSWORD_FIELD = (By.ID, "password")
SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
FLASH = (By.ID, "flash")
CHECKBOXES = (By.CSS_SELECTOR, "#checkboxes input[type='checkbox']")
HEADING = (By.CSS_SELECTOR, "#content h3")
STATUS_MESSAGE = (By.CSS_SELECTOR, "#content p")

LOGIN_CASES = [
    (
        USERNAME,
        PASSWORD,
        "/secure",
        "You logged into a secure area!",
    ),
    (
        USERNAME,
        "bad-password",
        "/login",
        "Your password is invalid!",
    ),
    (
        "unknown-user",
        PASSWORD,
        "/login",
        "Your username is invalid!",
    ),
    ("", PASSWORD, "/login", "Your username is invalid!"),
    (USERNAME, "", "/login", "Your password is invalid!"),
]
LOGIN_IDS = [
    "valid-credentials",
    "wrong-password",
    "unknown-user",
    "empty-username",
    "empty-password",
]

CHECKBOX_CASES = [
    (0, 1, True, "Checkboxes"),
    (0, 2, False, "Checkboxes"),
    (1, 1, False, "Checkboxes"),
    (1, 2, True, "Checkboxes"),
]
CHECKBOX_IDS = [
    "first-checked",
    "first-unchecked",
    "second-unchecked",
    "second-checked",
]

STATUS_CASES = [
    ("/status_codes/200", 200, "This page returned a 200 status code."),
    ("/status_codes/404", 404, "This page returned a 404 status code."),
    ("/status_codes/500", 500, "This page returned a 500 status code."),
]
STATUS_IDS = ["ok-200", "not-found-404", "server-error-500"]


@pytest.mark.parametrize(
    ("username", "password", "expected_path", "expected_flash"),
    LOGIN_CASES,
    ids=LOGIN_IDS,
)
def test_login_case(
    driver, wait, base_url, username, password, expected_path, expected_flash
):
    driver.get(f"{base_url}/login")
    driver.find_element(*USERNAME_FIELD).send_keys(username)
    driver.find_element(*PASSWORD_FIELD).send_keys(password)
    driver.find_element(*SUBMIT_BUTTON).click()

    visible_text = wait.until(EC.visibility_of_element_located(FLASH)).text
    flash_message = visible_text.removesuffix("×").strip()
    assert flash_message == expected_flash
    assert driver.current_url == f"{base_url}{expected_path}"


@pytest.mark.parametrize(
    ("index", "clicks", "expected_selected", "expected_heading"),
    CHECKBOX_CASES,
    ids=CHECKBOX_IDS,
)
def test_checkbox_case(
    driver, base_url, index, clicks, expected_selected, expected_heading
):
    driver.get(f"{base_url}/checkboxes")
    checkbox = driver.find_elements(*CHECKBOXES)[index]

    for _ in range(clicks):
        checkbox.click()

    assert checkbox.is_selected() is expected_selected
    assert driver.find_element(*HEADING).text == expected_heading


@pytest.mark.parametrize(
    ("path", "expected_status", "expected_message"),
    STATUS_CASES,
    ids=STATUS_IDS,
)
def test_status_case(
    driver, base_url, settings, path, expected_status, expected_message
):
    url = f"{base_url}{path}"
    response = requests.get(url, timeout=settings.timeout)
    assert response.status_code == expected_status

    driver.get(url)
    message = driver.find_element(*STATUS_MESSAGE).text.splitlines()[0]
    assert message == expected_message
