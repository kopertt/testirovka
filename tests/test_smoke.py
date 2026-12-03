def test_home_page_opens(driver, base_url):
    driver.get(base_url)
    assert driver.title == "The Internet"
