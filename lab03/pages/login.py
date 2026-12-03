from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class AuthPage:
    FLASH = (By.ID, "flash")

    def __init__(self, driver, base_url, wait):
        self.driver = driver
        self.base_url = base_url
        self.wait = wait

    @property
    def message(self):
        return self.wait.until(
            EC.visibility_of_element_located(self.FLASH)
        ).text


class LoginPage(AuthPage):
    PATH = "/login"
    USERNAME = (By.ID, "username")
    PASSWORD = (By.ID, "password")
    SUBMIT = (By.CSS_SELECTOR, "button[type='submit']")

    def open(self):
        self.driver.get(f"{self.base_url}{self.PATH}")
        return self

    def _submit(self, username, password):
        self.driver.find_element(*self.USERNAME).send_keys(username)
        self.driver.find_element(*self.PASSWORD).send_keys(password)
        submit = self.driver.find_element(*self.SUBMIT)
        submit.click()
        self.wait.until(EC.staleness_of(submit))

    def login(self, username, password):
        self._submit(username, password)
        return SecurePage(self.driver, self.base_url, self.wait)

    def try_login(self, username, password):
        self._submit(username, password)
        return self

    @property
    def path(self):
        return urlparse(self.driver.current_url).path


class SecurePage(AuthPage):
    LOGOUT = (By.LINK_TEXT, "Logout")
    HEADING = (By.CSS_SELECTOR, ".example h2")

    @property
    def heading(self):
        return self.wait.until(
            EC.visibility_of_element_located(self.HEADING)
        ).text

    def logout(self):
        logout = self.wait.until(EC.element_to_be_clickable(self.LOGOUT))
        logout.click()
        self.wait.until(EC.staleness_of(logout))
        return LoginPage(self.driver, self.base_url, self.wait)
