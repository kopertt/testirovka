from decimal import Decimal
from urllib.parse import urlparse

import pytest
import requests
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

TABLE = "#table1"
HEADERS = (By.CSS_SELECTOR, f"{TABLE} thead th")
ROWS = (By.CSS_SELECTOR, f"{TABLE} tbody tr")
DYNAMIC_ROWS = (By.CSS_SELECTOR, ".example .large-centered > .row")
IMAGES = (By.CSS_SELECTOR, ".example > img")
SCROLL_ITEMS = (By.CSS_SELECTOR, ".jscroll-added")
SCROLL_LOADING = (By.CSS_SELECTOR, ".jscroll-loading")


def table_records(driver):
    headers = [header.text for header in driver.find_elements(*HEADERS)]
    return [
        dict(
            zip(
                headers,
                (cell.text for cell in row.find_elements(By.TAG_NAME, "td")),
            )
        )
        for row in driver.find_elements(*ROWS)
    ]


def due_values(driver):
    return [
        Decimal(row["Due"].removeprefix("$")) for row in table_records(driver)
    ]


def test_table_contains_expected_row_and_cell(driver, base_url):
    driver.get(f"{base_url}/tables")

    rows = table_records(driver)

    assert len(rows) == 4
    [smith] = [row for row in rows if row["Last Name"] == "Smith"]
    assert smith["Email"] == "jsmith@gmail.com"


def test_due_column_total(driver, base_url):
    driver.get(f"{base_url}/tables")

    assert sum(due_values(driver)) == Decimal("251.00")


def test_due_header_sorts_values_in_both_directions(driver, wait, base_url):
    driver.get(f"{base_url}/tables")
    before = due_values(driver)
    due_header = (
        By.XPATH,
        "//table[@id='table1']//th[normalize-space(.)='Due']",
    )

    driver.find_element(*due_header).click()
    ascending = sorted(before)
    wait.until(lambda browser: due_values(browser) == ascending)

    driver.find_element(*due_header).click()
    descending = sorted(before, reverse=True)
    wait.until(lambda browser: due_values(browser) == descending)


def dynamic_row_structure(driver):
    return [
        (
            len(row.find_elements(By.CSS_SELECTOR, ".large-2 img")),
            bool(row.find_element(By.CSS_SELECTOR, ".large-10").text.strip()),
        )
        for row in driver.find_elements(*DYNAMIC_ROWS)
    ]


def test_dynamic_content_keeps_structure_after_reload(driver, base_url):
    driver.get(f"{base_url}/dynamic_content")
    expected = [(1, True)] * 3

    assert dynamic_row_structure(driver) == expected
    driver.refresh()

    assert dynamic_row_structure(driver) == expected


def test_refresh_invalidates_old_reference_and_refind_works(
    driver, wait, base_url
):
    driver.get(f"{base_url}/dynamic_content")
    old_row = driver.find_element(*DYNAMIC_ROWS)

    driver.refresh()

    with pytest.raises(StaleElementReferenceException):
        _ = old_row.text
    fresh_row = wait.until(EC.visibility_of_element_located(DYNAMIC_ROWS))
    assert fresh_row.find_element(By.CSS_SELECTOR, ".large-10").text.strip()


def test_browser_identifies_broken_and_working_images(driver, wait, base_url):
    driver.get(f"{base_url}/broken_images")
    images = driver.find_elements(*IMAGES)
    assert len(images) == 3
    wait.until(
        lambda _: all(image.get_property("complete") for image in images)
    )

    broken = {
        urlparse(image.get_property("src")).path
        for image in images
        if image.get_property("naturalWidth") == 0
    }

    assert broken == {"/asdf.jpg", "/hjkl.jpg"}
    [working] = [
        image
        for image in images
        if urlparse(image.get_property("src")).path == "/img/avatar-blank.jpg"
    ]
    assert working.get_property("naturalWidth") > 0


def test_http_identifies_image_response_statuses(driver, base_url):
    driver.get(f"{base_url}/broken_images")
    statuses = {}
    for image in driver.find_elements(*IMAGES):
        url = image.get_property("src")
        response = requests.get(url, timeout=10)
        statuses[urlparse(url).path] = response.status_code
        if response.ok:
            assert response.headers["Content-Type"].startswith("image/")

    assert statuses == {
        "/asdf.jpg": 404,
        "/hjkl.jpg": 404,
        "/img/avatar-blank.jpg": 200,
    }


def test_infinite_scroll_loads_another_content_block(driver, wait, base_url):
    driver.get(f"{base_url}/infinite_scroll")
    # jScroll inserts a visible loading placeholder before the text arrives.
    before = wait.until(
        lambda browser: (
            not browser.find_elements(*SCROLL_LOADING)
            and browser.find_elements(*SCROLL_ITEMS)
            and browser.execute_script(
                "return document.scrollingElement.scrollHeight > innerHeight"
            )
            and len(browser.find_elements(*SCROLL_ITEMS))
        )
    )

    ActionChains(driver).send_keys(Keys.END).perform()

    def new_text(browser):
        items = browser.find_elements(*SCROLL_ITEMS)
        if len(items) <= before or items[before].find_elements(
            *SCROLL_LOADING
        ):
            return ""
        return items[before].text.strip()

    assert wait.until(new_text)
