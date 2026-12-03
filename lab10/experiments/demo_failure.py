"""Демонстрация скриншота при ошибке для запуска по явному пути."""


def test_screenshot_is_saved_on_failed_assertion(driver, base_url):
    driver.get(f"{base_url}/tables")
    assert driver.title == "Заведомо неверный заголовок"
