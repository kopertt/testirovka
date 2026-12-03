import pytest
from selene import Browser, Config

from framework.browser import build_driver


@pytest.fixture(scope="session")
def selene_config(settings, base_url):
    return Config(
        base_url=base_url,
        driver_name=settings.browser,
        timeout=settings.timeout,
        window_width=settings.width,
        window_height=settings.height,
        hold_driver_at_exit=True,
        save_screenshot_on_failure=True,
        save_page_source_on_failure=True,
    )


@pytest.fixture
def selene_browser(settings, selene_config, tmp_path):
    driver = build_driver(settings)
    try:
        config = selene_config.with_(
            driver=driver,
            reports_folder=str(tmp_path / "selene"),
        )
        yield Browser(config)
    finally:
        driver.quit()
