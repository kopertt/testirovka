import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

START = (By.CSS_SELECTOR, "#start button")
LOADING = (By.ID, "loading")
RESULT = (By.CSS_SELECTOR, "#finish h4")
CHECKBOX = (By.CSS_SELECTOR, "#checkbox-example input[type='checkbox']")
TOGGLE_CHECKBOX = (By.CSS_SELECTOR, "#checkbox-example button")
MESSAGE = (By.ID, "message")
TEXT_FIELD = (By.CSS_SELECTOR, "#input-example input")
TOGGLE_INPUT = (By.CSS_SELECTOR, "#input-example button")


@pytest.mark.parametrize("example", [1, 2], ids=["hidden", "inserted"])
def test_start_displays_hello_world(driver, wait, base_url, example):
    driver.get(f"{base_url}/dynamic_loading/{example}")
    driver.find_element(*START).click()

    # Start leads to a visible result, whether it was hidden or absent.
    result = wait.until(EC.visibility_of_element_located(RESULT))
    assert result.text == "Hello World!"


def test_message_is_not_visible_during_loading(driver, wait, base_url):
    driver.get(f"{base_url}/dynamic_loading/1")
    driver.find_element(*START).click()

    # The spinner marks the interval before the result is rendered.
    wait.until(EC.visibility_of_element_located(LOADING))
    assert not driver.find_element(*RESULT).is_displayed()

    # The transition is complete when the spinner has disappeared.
    wait.until(EC.invisibility_of_element_located(LOADING))
    assert driver.find_element(*RESULT).text == "Hello World!"


def test_checkbox_can_be_recreated_and_checked(driver, wait, base_url):
    driver.get(f"{base_url}/dynamic_controls")
    driver.find_element(*TOGGLE_CHECKBOX).click()

    # Remove detaches the checkbox from the DOM.
    wait.until(EC.invisibility_of_element_located(CHECKBOX))

    # The button becomes available again once removal is complete.
    wait.until(EC.element_to_be_clickable(TOGGLE_CHECKBOX)).click()

    # Add creates a new selectable checkbox.
    checkbox = wait.until(EC.element_to_be_clickable(CHECKBOX))
    checkbox.click()
    assert checkbox.is_selected()
    assert driver.find_element(*MESSAGE).text == "It's back!"


def test_enabled_input_accepts_text(driver, wait, base_url):
    driver.get(f"{base_url}/dynamic_controls")
    assert not driver.find_element(*TEXT_FIELD).is_enabled()
    driver.find_element(*TOGGLE_INPUT).click()

    # The field is visible and enabled after the async transition.
    field = wait.until(EC.element_to_be_clickable(TEXT_FIELD))
    field.send_keys("Variant 8")

    assert field.get_property("value") == "Variant 8"
    assert driver.find_element(*MESSAGE).text == "It's enabled!"


def test_disable_button_locks_the_input(driver, wait, base_url):
    driver.get(f"{base_url}/dynamic_controls")
    driver.find_element(*TOGGLE_INPUT).click()

    # Disable is clickable only after the previous Enable completes.
    wait.until(EC.text_to_be_present_in_element(TOGGLE_INPUT, "Disable"))
    driver.find_element(*TOGGLE_INPUT).click()

    # Wait for the text confirming the field has been disabled.
    wait.until(EC.text_to_be_present_in_element(MESSAGE, "It's disabled!"))
    assert not driver.find_element(*TEXT_FIELD).is_enabled()
