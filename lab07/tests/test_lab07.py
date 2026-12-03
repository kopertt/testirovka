import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

MODAL = (By.ID, "modal")
FLASH = (By.ID, "flash")
NOTIFICATION_LINK = (By.LINK_TEXT, "Click here")
NOTIFICATIONS = {
    "Action successful": "success",
    "Action unsuccessful, please try again": "failure",
    "Action unsuccesful, please try again": "failure",
}
DOWNLOAD_FILE = "1Mb.dat"
DOWNLOAD_SIZE = 1024 * 1024


def test_download_saves_complete_file(driver, wait, base_url, download_dir):
    driver.get(f"{base_url}/download")
    assert not list(download_dir.iterdir())

    driver.find_element(By.LINK_TEXT, DOWNLOAD_FILE).click()
    downloaded = download_dir / DOWNLOAD_FILE
    wait.until(
        lambda _: (
            downloaded.is_file() and downloaded.stat().st_size == DOWNLOAD_SIZE
        )
    )

    assert downloaded.stat().st_size == DOWNLOAD_SIZE


def test_uploads_file_created_by_test(driver, wait, base_url, upload_path):
    upload_path.write_text(
        "Variant 8: Selenium upload test.\n", encoding="utf-8"
    )
    driver.get(f"{base_url}/upload")

    driver.find_element(By.ID, "file-upload").send_keys(str(upload_path))
    driver.find_element(By.ID, "file-submit").click()

    uploaded = wait.until(
        EC.visibility_of_element_located((By.ID, "uploaded-files"))
    )
    assert driver.find_element(By.TAG_NAME, "h3").text == "File Uploaded!"
    assert uploaded.text == upload_path.name


def test_notification_returns_two_known_messages(driver, wait, base_url):
    driver.get(f"{base_url}/notification_message_rendered")
    observed = set()
    for _ in range(24):
        driver.find_element(*NOTIFICATION_LINK).click()
        flash = wait.until(EC.visibility_of_element_located(FLASH))
        message = flash.text.splitlines()[0].strip()
        assert message in NOTIFICATIONS, (
            f"Unexpected notification: {message!r}"
        )
        observed.add(NOTIFICATIONS[message])
        if len(observed) == 2:
            break

    assert observed == {"success", "failure"}, f"Observed: {observed!r}"


def close_entry_ad(driver, wait):
    modal = wait.until(EC.visibility_of_element_located(MODAL))
    # The pop-in animation moves the button while the modal is visible.
    wait.until(
        lambda browser: browser.execute_script(
            "return arguments[0].getAnimations({subtree: true})"
            ".every(animation => animation.playState === 'finished')",
            modal,
        )
    )
    close = (By.CSS_SELECTOR, "#modal .modal-footer p")
    wait.until(EC.element_to_be_clickable(close)).click()
    wait.until(EC.invisibility_of_element_located(MODAL))


def test_entry_ad_closes(driver, wait, base_url):
    driver.get(f"{base_url}/entry_ad")

    close_entry_ad(driver, wait)

    assert driver.find_element(By.ID, "page-footer").is_displayed()


def test_entry_ad_stays_closed_after_refresh(driver, wait, base_url):
    driver.get(f"{base_url}/entry_ad")
    original_session = driver.get_cookie("rack.session")
    close_entry_ad(driver, wait)
    # The server saves the preference through a jQuery POST after the click.
    wait.until(
        lambda browser: browser.execute_script("return jQuery.active === 0")
    )
    wait.until(
        lambda browser: browser.get_cookie("rack.session") != original_session,
        "Closing the modal did not update the browser session cookie",
    )

    driver.refresh()

    assert driver.find_element(By.TAG_NAME, "h3").is_displayed()
    # The ad normally opens after 500 ms, so observe it past that deadline.
    with pytest.raises(TimeoutException):
        WebDriverWait(driver, 2).until(EC.visibility_of_element_located(MODAL))
