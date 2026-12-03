from decimal import Decimal

from lab10.pages.tables import TablesPage


def test_due_sum_minimum_and_maximum(driver, base_url, wait):
    page = TablesPage(driver, base_url, wait).open()
    amounts = page.due_amounts()

    assert len(amounts) == 4
    assert sum(amounts) == Decimal("251.00")
    assert min(amounts) == Decimal("50.00")
    assert max(amounts) == Decimal("100.00")


def test_due_sorting_both_directions(driver, base_url, wait):
    page = TablesPage(driver, base_url, wait).open()
    amounts = page.due_amounts()

    ascending = sorted(amounts)
    page.click_due_header()
    assert page.wait_for_due_order(ascending) == ascending

    descending = sorted(amounts, reverse=True)
    page.click_due_header()
    assert page.wait_for_due_order(descending) == descending
