from contextlib import contextmanager

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

EDITOR = (By.ID, "mce_0_ifr")
EDITOR_PARAGRAPH = (By.CSS_SELECTOR, "#tinymce p")
HEADING = (By.CSS_SELECTOR, ".example h3")
ALERT_RESULT = (By.ID, "result")


@contextmanager
def inside_editor(driver, wait):
    # TinyMCE initializes before its iframe settles below the toolbar.
    wait.until(
        lambda browser: browser.execute_script(
            """
            const editor = window.tinymce?.activeEditor;
            const frame = document.getElementById('mce_0_ifr');
            if (!editor?.initialized || !frame ||
                !editor.getBody()?.isContentEditable) return false;
            const rect = frame.getBoundingClientRect();
            return rect.height > 100 && document.elementFromPoint(
                rect.left + 24, rect.top + 24
            ) === frame;
            """
        )
    )
    wait.until(EC.frame_to_be_available_and_switch_to_it(EDITOR))
    try:
        # TinyMCE creates the iframe before inserting the editor paragraph.
        yield wait.until(EC.visibility_of_element_located(EDITOR_PARAGRAPH))
    finally:
        driver.switch_to.default_content()


def test_reads_editor_content_in_iframe(driver, wait, base_url):
    driver.get(f"{base_url}/iframe")

    with inside_editor(driver, wait) as paragraph:
        assert paragraph.text == "Your content goes here."


def test_appends_text_in_iframe(driver, wait, base_url):
    driver.get(f"{base_url}/iframe")

    with inside_editor(driver, wait) as paragraph:
        paragraph.click()
        driver.switch_to.active_element.send_keys(Keys.END, " Variant 8.")
        wait.until(
            EC.text_to_be_present_in_element(EDITOR_PARAGRAPH, "Variant 8.")
        )
        assert paragraph.text == "Your content goes here. Variant 8."


def test_returns_to_original_document(driver, wait, base_url):
    driver.get(f"{base_url}/iframe")
    original_window = driver.current_window_handle

    with inside_editor(driver, wait) as paragraph:
        assert paragraph.is_displayed()
        assert not driver.find_elements(*HEADING)

    assert driver.current_window_handle == original_window
    heading = driver.find_element(*HEADING)
    assert heading.text == "An iFrame containing the TinyMCE WYSIWYG Editor"


def test_reads_nested_frames_and_returns_to_parents(driver, wait, base_url):
    driver.get(f"{base_url}/nested_frames")

    wait.until(
        EC.frame_to_be_available_and_switch_to_it((By.NAME, "frame-top"))
    )
    try:
        children = [
            ("frame-left", "LEFT"),
            ("frame-middle", "MIDDLE"),
            ("frame-right", "RIGHT"),
        ]
        for frame_name, expected in children:
            frame = (By.NAME, frame_name)
            wait.until(EC.frame_to_be_available_and_switch_to_it(frame))
            try:
                assert (
                    driver.find_element(By.TAG_NAME, "body").text == expected
                )
            finally:
                driver.switch_to.parent_frame()
            assert driver.find_element(*frame).is_enabled()
    finally:
        driver.switch_to.default_content()

    bottom = (By.NAME, "frame-bottom")
    wait.until(EC.frame_to_be_available_and_switch_to_it(bottom))
    try:
        assert driver.find_element(By.TAG_NAME, "body").text == "BOTTOM"
    finally:
        driver.switch_to.default_content()
    assert len(driver.find_elements(By.TAG_NAME, "frame")) == 2


@pytest.mark.parametrize(
    ("button", "alert_text", "input_text", "dismiss", "result"),
    [
        pytest.param(
            "jsAlert()",
            "I am a JS Alert",
            None,
            False,
            "You successfully clicked an alert",
            id="accept-alert",
        ),
        pytest.param(
            "jsConfirm()",
            "I am a JS Confirm",
            None,
            True,
            "You clicked: Cancel",
            id="dismiss-confirm",
        ),
        pytest.param(
            "jsPrompt()",
            "I am a JS prompt",
            "Variant 8",
            False,
            "You entered: Variant 8",
            id="type-and-accept-prompt",
        ),
    ],
)
def test_alert_returns_result(
    driver, wait, base_url, button, alert_text, input_text, dismiss, result
):
    driver.get(f"{base_url}/javascript_alerts")
    driver.find_element(By.CSS_SELECTOR, f'button[onclick="{button}"]').click()
    alert = wait.until(EC.alert_is_present())
    actual_text = alert.text
    if input_text is not None:
        alert.send_keys(input_text)
    if dismiss:
        alert.dismiss()
    else:
        alert.accept()

    assert actual_text == alert_text
    assert driver.find_element(*ALERT_RESULT).text == result


def test_closes_child_window_and_returns_to_original(driver, wait, base_url):
    driver.get(f"{base_url}/windows")
    original = driver.current_window_handle
    initial_handles = set(driver.window_handles)

    driver.find_element(By.LINK_TEXT, "Click Here").click()
    wait.until(EC.new_window_is_opened(initial_handles))

    [child] = set(driver.window_handles) - initial_handles
    driver.switch_to.window(child)
    try:
        wait.until(EC.title_is("New Window"))
        assert driver.find_element(By.TAG_NAME, "h3").text == "New Window"
    finally:
        driver.close()
        driver.switch_to.window(original)

    assert driver.current_window_handle == original
    assert set(driver.window_handles) == initial_handles
    assert driver.find_element(*HEADING).text == "Opening a new window"
