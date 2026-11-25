from __future__ import annotations

from collections.abc import Mapping

from playwright.sync_api import Locator, Page, expect

from abstract import AbstractForm, AbstractInput, AbstractPage

from .inputs import CheckboxInput, TextInput


class TodoForm(AbstractForm):
    """The "new todo" form: a single ``text`` field, submitted with Enter."""

    def __init__(self, root: Locator) -> None:
        super().__init__(root)
        self.text = TextInput(root.get_by_label("New todo"))

    @property
    def fields(self) -> Mapping[str, AbstractInput]:
        return {"text": self.text}

    def submit(self) -> None:
        self.text.locator.press("Enter")


class TodoPage(AbstractPage):
    """Page object for the todo list screen.

    The demo app shows this screen only after signing in, so reach it with
    ``LoginAction`` rather than ``open()``.
    """

    path = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading: Locator = page.get_by_role("heading", name="Todos")
        self.user_name: Locator = page.locator("#user-name")
        self.form = TodoForm(page.locator("#todo-form"))
        self.new_todo: Locator = self.form.text.locator
        self.items: Locator = page.get_by_role("list", name="Todo list").get_by_role("listitem")
        self.count: Locator = page.get_by_test_id("todo-count")
        self.logout_button: Locator = page.get_by_role("button", name="Sign out")

    def wait_until_loaded(self) -> None:
        expect(self.heading).to_be_visible()

    def add(self, *texts: str) -> None:
        for text in texts:
            self.form.fill_and_submit({"text": text})

    def checkbox(self, text: str) -> CheckboxInput:
        return CheckboxInput(self.page.get_by_label(f"Toggle {text}"))

    def toggle(self, text: str) -> None:
        box = self.checkbox(text)
        box.set_value(not box.get_value())

    def delete(self, text: str) -> None:
        self.page.get_by_role("button", name=f"Delete {text}").click()

    def logout(self) -> None:
        self.logout_button.click()
