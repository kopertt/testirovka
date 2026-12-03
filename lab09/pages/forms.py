from selenium.webdriver.common.by import By


class LoginPage:
    PATH = "/login"
    USERNAME = "#username"
    PASSWORD = "#password"
    SUBMIT = 'button[type="submit"]'
    FLASH = "#flash"
    LOGOUT = (By.LINK_TEXT, "Logout")

    def __init__(self, browser):
        self.browser = browser

    def open(self):
        self.browser.open(self.PATH)
        return self

    def submit(self, username, password):
        self.browser.element(self.USERNAME).set_value(username)
        self.browser.element(self.PASSWORD).set_value(password)
        self.browser.element(self.SUBMIT).click()
        return self

    def logout(self):
        self.browser.element(self.LOGOUT).click()
        return self

    @property
    def flash(self):
        return self.browser.element(self.FLASH)


class CheckboxesPage:
    PATH = "/checkboxes"
    CHECKBOXES = '#checkboxes input[type="checkbox"]'

    def __init__(self, browser):
        self.browser = browser

    def open(self):
        self.browser.open(self.PATH)
        return self

    @property
    def checkboxes(self):
        return self.browser.all(self.CHECKBOXES)
