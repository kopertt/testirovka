import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    base_url: str
    browser: str
    timeout: float
    headless: bool
    browser_binary: str | None
    driver_path: str | None
    width: int = 1280
    height: int = 900

    @classmethod
    def from_env(cls) -> "Settings":
        browser = os.getenv("BROWSER", "chrome").strip().lower()
        if browser not in {"chrome", "firefox"}:
            raise ValueError("BROWSER must be chrome or firefox")
        timeout = float(os.getenv("TIMEOUT", "10"))
        if timeout <= 0:
            raise ValueError("TIMEOUT must be greater than zero")
        headless = os.getenv("HEADLESS", "1")
        if headless not in {"0", "1"}:
            raise ValueError("HEADLESS must be 0 or 1")
        return cls(
            base_url=os.getenv(
                "BASE_URL", "https://the-internet.herokuapp.com"
            ).rstrip("/"),
            browser=browser,
            timeout=timeout,
            headless=headless == "1",
            browser_binary=os.getenv("BROWSER_BINARY"),
            driver_path=os.getenv("DRIVER_PATH"),
        )
