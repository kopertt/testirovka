"""Эксперименты с намеренными падениями, запускаемые явно."""

from time import sleep
from urllib.parse import quote

import pytest
from selenium.webdriver.common.by import By


def test_live_result_without_wait(driver, base_url):
    driver.get(f"{base_url}/dynamic_loading/2")
    driver.find_element(By.CSS_SELECTOR, "#start button").click()

    assert driver.find_element(By.CSS_SELECTOR, "#finish h4").text == (
        "Hello World!"
    )


def test_live_result_after_fixed_pause(driver, base_url):
    driver.get(f"{base_url}/dynamic_loading/2")
    driver.find_element(By.CSS_SELECTOR, "#start button").click()

    sleep(3)
    assert driver.find_element(By.CSS_SELECTOR, "#finish h4").text == (
        "Hello World!"
    )


@pytest.mark.parametrize("delay_ms", [1200, 4800], ids=["fast", "slow"])
def test_fixed_pause_with_two_render_times(driver, delay_ms):
    html = f"""<!doctype html>
    <button id="start" onclick="setTimeout(() => {{
      const result = document.createElement('p');
      result.id = 'result';
      result.textContent = 'Hello World!';
      document.body.append(result);
    }}, {delay_ms})">Start</button>
    """
    driver.get(f"data:text/html;charset=utf-8,{quote(html)}")
    driver.find_element(By.ID, "start").click()

    sleep(3)
    assert driver.find_element(By.ID, "result").text == "Hello World!"
