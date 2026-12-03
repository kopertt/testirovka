import pytest
from selene import be, have

from lab09.pages.dynamic import (
    AddRemovePage,
    DynamicControlsPage,
    DynamicLoadingPage,
)
from lab09.pages.forms import CheckboxesPage, LoginPage

USERNAME = "tomsmith"
PASSWORD = "SuperSecretPassword!"


def test_valid_login(selene_browser):
    page = LoginPage(selene_browser).open().submit(USERNAME, PASSWORD)

    page.flash.should(be.visible).should(
        have.text("You logged into a secure area!")
    )
    selene_browser.should(have.url_containing("/secure"))


@pytest.mark.parametrize(
    ("username", "password", "error"),
    [
        pytest.param(
            USERNAME,
            "bad-password",
            "Your password is invalid!",
            id="wrong-password",
        ),
        pytest.param("", "", "Your username is invalid!", id="empty-fields"),
    ],
)
def test_invalid_login(selene_browser, username, password, error):
    page = LoginPage(selene_browser).open().submit(username, password)

    page.flash.should(be.visible).should(have.text(error))
    selene_browser.should(have.url_containing("/login"))


def test_logout(selene_browser):
    page = LoginPage(selene_browser).open().submit(USERNAME, PASSWORD)
    selene_browser.should(have.url_containing("/secure"))

    page.logout()

    page.flash.should(have.text("You logged out of the secure area!"))
    selene_browser.should(have.url_containing("/login"))


def test_checkboxes_can_be_toggled_both_ways(selene_browser):
    checkboxes = CheckboxesPage(selene_browser).open().checkboxes
    checkboxes.should(have.size(2))

    checkboxes[0].should(be.selected.not_).click().should(be.selected)
    checkboxes[0].click().should(be.selected.not_)
    checkboxes[1].should(be.selected).click().should(be.selected.not_)
    checkboxes[1].click().should(be.selected)


def test_add_and_remove_elements(selene_browser):
    page = AddRemovePage(selene_browser).open()
    page.delete_buttons.should(have.size(0))

    page.add(3)
    page.delete_buttons.should(have.size(3))

    page.remove_last()
    page.delete_buttons.should(have.size(2))


@pytest.mark.parametrize(
    "example", [1, 2], ids=["hidden-element", "new-element"]
)
def test_dynamic_loading_shows_hello_world(selene_browser, example):
    page = DynamicLoadingPage(selene_browser).open(example)
    page.result.should(be.not_.visible)

    page.start()

    page.result.should(be.visible).should(have.exact_text("Hello World!"))


def test_dynamic_controls_enable_and_disable_input(selene_browser):
    page = DynamicControlsPage(selene_browser).open()
    page.text_field.should(be.disabled)

    page.toggle_input()
    page.message.should(have.exact_text("It's enabled!"))
    page.text_field.should(be.enabled).type("Selene").should(have.value("Selene"))

    page.toggle_input()
    page.text_field.should(be.disabled)
    page.message.should(have.exact_text("It's disabled!"))
