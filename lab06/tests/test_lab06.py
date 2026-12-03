import pytest
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

KEY_INPUT = (By.ID, "target")
KEY_RESULT = (By.ID, "result")
NUMBER_INPUT = (By.CSS_SELECTOR, "input[type=number]")


@pytest.mark.parametrize(
    ("key", "label"),
    [
        pytest.param(Keys.ESCAPE, "ESCAPE", id="escape"),
        pytest.param(Keys.TAB, "TAB", id="tab"),
        pytest.param(Keys.ARROW_LEFT, "LEFT", id="left"),
        pytest.param(Keys.ARROW_RIGHT, "RIGHT", id="right"),
        pytest.param(Keys.BACKSPACE, "BACK_SPACE", id="backspace"),
        pytest.param(Keys.SPACE, "SPACE", id="space"),
    ],
)
def test_key_press_reports_key_name(driver, base_url, key, label):
    driver.get(f"{base_url}/key_presses")

    driver.find_element(*KEY_INPUT).send_keys(key)

    assert driver.find_element(*KEY_RESULT).text == f"You entered: {label}"


def test_text_input_keeps_entered_value(driver, base_url):
    driver.get(f"{base_url}/key_presses")
    field = driver.find_element(*KEY_INPUT)
    field.send_keys("variant8")

    assert field.get_property("value") == "variant8"
    assert driver.find_element(*KEY_RESULT).text == "You entered: 8"


@pytest.mark.parametrize(
    ("value", "label"),
    [("1", "Option 1"), ("2", "Option 2")],
    ids=["option-1", "option-2"],
)
def test_dropdown_selects_each_enabled_option(
    driver, wait, base_url, value, label
):
    driver.get(f"{base_url}/dropdown")
    dropdown = (By.ID, "dropdown")
    wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, f'#dropdown option[value="{value}"]')
        )
    )
    select = Select(driver.find_element(*dropdown))

    select.select_by_value(value)

    selected = select.first_selected_option
    assert selected.get_property("value") == value
    assert selected.text == label


@pytest.mark.parametrize(
    "index", [1, 2, 3], ids=["user-1", "user-2", "user-3"]
)
def test_hover_shows_user_caption(driver, wait, base_url, index):
    driver.get(f"{base_url}/hovers")
    figure = f".figure:nth-of-type({index})"
    image = driver.find_element(By.CSS_SELECTOR, f"{figure} img")
    caption = (By.CSS_SELECTOR, f"{figure} .figcaption")

    assert not driver.find_element(*caption).is_displayed()
    ActionChains(driver).move_to_element(image).perform()

    shown_caption = wait.until(EC.visibility_of_element_located(caption))
    assert (
        shown_caption.find_element(By.TAG_NAME, "h5").text
        == f"name: user{index}"
    )
    assert shown_caption.find_element(
        By.LINK_TEXT, "View profile"
    ).is_displayed()


def test_number_input_accepts_digits(driver, base_url):
    driver.get(f"{base_url}/inputs")
    field = driver.find_element(*NUMBER_INPUT)

    field.send_keys("42")

    assert field.get_property("value") == "42"


def test_number_input_rejects_letters(driver, base_url):
    driver.get(f"{base_url}/inputs")
    field = driver.find_element(*NUMBER_INPUT)
    field.send_keys("42")

    field.send_keys("abc")

    assert field.get_property("value") == "42"


def test_horizontal_slider_reports_value_after_arrow_keys(driver, base_url):
    driver.get(f"{base_url}/horizontal_slider")
    slider = driver.find_element(By.CSS_SELECTOR, "input[type=range]")

    slider.send_keys(Keys.HOME, *([Keys.ARROW_RIGHT] * 5))

    assert slider.get_property("value") == "2.5"
    assert driver.find_element(By.ID, "range").text == "2.5"


def test_drag_and_drop_exchanges_column_labels(driver, wait, base_url):
    driver.get(f"{base_url}/drag_and_drop")
    source = driver.find_element(By.ID, "column-a")
    target = driver.find_element(By.ID, "column-b")

    # Move the pointer once to start the HTML5 drag before reaching the target.
    (
        ActionChains(driver)
        .click_and_hold(source)
        .move_by_offset(15, 0)
        .move_to_element(target)
        .move_by_offset(5, 0)
        .release()
        .perform()
    )

    header_a = (By.CSS_SELECTOR, "#column-a header")
    header_b = (By.CSS_SELECTOR, "#column-b header")
    wait.until(EC.text_to_be_present_in_element(header_a, "B"))
    assert driver.find_element(*header_a).text == "B"
    assert driver.find_element(*header_b).text == "A"
