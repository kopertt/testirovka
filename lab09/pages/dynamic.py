from selenium.webdriver.common.by import By


class AddRemovePage:
    PATH = "/add_remove_elements/"
    ADD = (By.XPATH, '//button[normalize-space()="Add Element"]')
    DELETE = "#elements .added-manually"

    def __init__(self, browser):
        self.browser = browser

    def open(self):
        self.browser.open(self.PATH)
        return self

    def add(self, count):
        for _ in range(count):
            self.browser.element(self.ADD).click()
        return self

    def remove_last(self):
        self.delete_buttons[-1].click()
        return self

    @property
    def delete_buttons(self):
        return self.browser.all(self.DELETE)


class DynamicLoadingPage:
    START = "#start button"
    FINISH = "#finish h4"

    def __init__(self, browser):
        self.browser = browser

    def open(self, example):
        self.browser.open(f"/dynamic_loading/{example}")
        return self

    def start(self):
        self.browser.element(self.START).click()
        return self

    @property
    def result(self):
        return self.browser.element(self.FINISH)


class DynamicControlsPage:
    PATH = "/dynamic_controls"
    INPUT_FORM = "#input-example"
    TOGGLE = f"{INPUT_FORM} button"
    TEXT_FIELD = f'{INPUT_FORM} input[type="text"]'
    MESSAGE = f"{INPUT_FORM} #message"

    def __init__(self, browser):
        self.browser = browser

    def open(self):
        self.browser.open(self.PATH)
        return self

    def toggle_input(self):
        self.browser.element(self.TOGGLE).click()
        return self

    @property
    def text_field(self):
        return self.browser.element(self.TEXT_FIELD)

    @property
    def message(self):
        return self.browser.element(self.MESSAGE)
