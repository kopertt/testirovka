from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.remote.webdriver import WebDriver

from framework.config import Settings


def build_driver(
    settings: Settings, download_dir: Path | None = None
) -> WebDriver:
    if settings.browser == "chrome":
        options = webdriver.ChromeOptions()
        options.page_load_strategy = "eager"
        if settings.headless:
            options.add_argument("--headless=new")
            options.add_argument("--remote-debugging-pipe")
        options.add_argument(
            f"--window-size={settings.width},{settings.height}"
        )
        if download_dir is not None:
            options.add_experimental_option(
                "prefs",
                {
                    "download.default_directory": str(download_dir),
                    "download.prompt_for_download": False,
                    "download.directory_upgrade": True,
                },
            )
        if settings.browser_binary:
            options.binary_location = settings.browser_binary
        driver = webdriver.Chrome(
            options=options, service=ChromeService(settings.driver_path)
        )
    else:
        options = webdriver.FirefoxOptions()
        options.page_load_strategy = "eager"
        if settings.headless:
            options.add_argument("-headless")
        if settings.browser_binary:
            options.binary_location = settings.browser_binary
        if download_dir is not None:
            options.set_preference("browser.download.folderList", 2)
            options.set_preference("browser.download.dir", str(download_dir))
            options.set_preference(
                "browser.helperApps.neverAsk.saveToDisk",
                "application/octet-stream,text/plain,application/pdf",
            )
            options.set_preference("pdfjs.disabled", True)
        driver = webdriver.Firefox(
            options=options, service=FirefoxService(settings.driver_path)
        )

    try:
        if settings.browser == "chrome" and settings.headless and download_dir:
            driver.execute_cdp_cmd(
                "Browser.setDownloadBehavior",
                {"behavior": "allow", "downloadPath": str(download_dir)},
            )
        driver.set_window_size(settings.width, settings.height)
        driver.set_page_load_timeout(max(30, settings.timeout))
    except Exception:
        driver.quit()
        raise
    return driver
