"""Run explicitly to demonstrate Selene's timeout artifacts."""

from selene import have

from lab09.pages.forms import LoginPage


def test_selene_saves_screenshot_on_timeout(selene_browser):
    page = LoginPage(selene_browser).open().submit("tomsmith", "bad-password")
    page.flash.should(have.text("You logged into a secure area!"))
