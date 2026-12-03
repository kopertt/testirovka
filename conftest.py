import os
import re
from base64 import b64decode
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
import pytest_html
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.support.ui import WebDriverWait

from framework.browser import build_driver
from framework.config import Settings


@pytest.fixture(scope="session")
def settings():
    return Settings.from_env()


@pytest.fixture(scope="session")
def base_url(settings):
    return settings.base_url


@pytest.fixture
def download_dir():
    parent = os.getenv("DOWNLOAD_ROOT")
    if parent:
        Path(parent).mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="lab-download-", dir=parent) as directory:
        yield Path(directory).resolve()


@pytest.fixture
def driver(settings, download_dir):
    browser = build_driver(settings, download_dir)
    try:
        yield browser
    finally:
        browser.quit()


@pytest.fixture
def wait(driver, settings):
    return WebDriverWait(driver, settings.timeout)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    result = yield
    report = result.get_result()
    if report.when not in {"setup", "call"} or not report.failed:
        return
    browser = item.funcargs.get("driver")
    selene_browser = item.funcargs.get("selene_browser")
    if browser is None and selene_browser is not None:
        browser = selene_browser.driver
    if browser is None:
        return

    try:
        screenshot = browser.get_screenshot_as_base64()
    except WebDriverException as error:
        report.sections.append(("Screenshot", str(error)))
        return

    directory = Path("artifacts/screenshots")
    directory.mkdir(parents=True, exist_ok=True)
    key = re.sub(r"[^a-zA-Z0-9._-]+", "_", item.nodeid)
    path = directory / f"{key}-{report.when}.png"
    path.write_bytes(b64decode(screenshot))
    report.extras = [
        *getattr(report, "extras", []),
        pytest_html.extras.png(screenshot, name="Скриншот при падении"),
    ]
