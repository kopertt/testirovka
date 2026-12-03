from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class TablesPage:
    PATH = "/tables"
    HEADERS = (By.CSS_SELECTOR, "#table1 thead th")
    ROWS = (By.CSS_SELECTOR, "#table1 tbody tr")
    CELLS = (By.TAG_NAME, "td")
    DUE = "Due"

    def __init__(self, driver, base_url, wait):
        self.driver = driver
        self.base_url = base_url
        self.wait = wait

    def open(self):
        self.driver.get(f"{self.base_url}{self.PATH}")
        self.wait.until(EC.presence_of_all_elements_located(self.ROWS))
        return self

    def _due_column_index(self):
        headers = self.driver.find_elements(*self.HEADERS)
        return next(
            i
            for i, header in enumerate(headers)
            if header.text.strip() == self.DUE
        )

    def due_amounts(self):
        index = self._due_column_index()
        rows = self.driver.find_elements(*self.ROWS)
        return [
            Decimal(
                row.find_elements(*self.CELLS)[index].text.removeprefix("$")
            )
            for row in rows
        ]

    def click_due_header(self):
        index = self._due_column_index()
        self.driver.find_elements(*self.HEADERS)[index].click()
        return self

    def wait_for_due_order(self, expected):
        def read_expected_order(_driver):
            amounts = self.due_amounts()
            return amounts if amounts == expected else False

        return self.wait.until(read_expected_order)
