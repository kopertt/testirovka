from selenium.webdriver.common.by import By


class AddRemovePage:
    PATH = "/add_remove_elements/"
    ADD_BUTTON = (By.CSS_SELECTOR, ".example > button")
    DELETE_BUTTONS = (By.CSS_SELECTOR, "#elements button")

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url

    def open(self):
        self.driver.get(f"{self.base_url}{self.PATH}")
        return self

    def add(self, count):
        for _ in range(count):
            self.driver.find_element(*self.ADD_BUTTON).click()
        return self

    def remove_last(self):
        self.driver.find_elements(*self.DELETE_BUTTONS)[-1].click()
        return self

    @property
    def count(self):
        return len(self.driver.find_elements(*self.DELETE_BUTTONS))
