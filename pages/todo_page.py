from playwright.sync_api import Locator, Page


class TodoPage:
    """Page object for the todo list screen."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.heading: Locator = page.get_by_role("heading", name="Todos")
        self.user_name: Locator = page.locator("#user-name")
        self.new_todo: Locator = page.get_by_label("New todo")
        self.items: Locator = page.get_by_role("list", name="Todo list").get_by_role("listitem")
        self.count: Locator = page.get_by_test_id("todo-count")
        self.logout_button: Locator = page.get_by_role("button", name="Sign out")

    def add(self, *texts: str) -> None:
        for text in texts:
            self.new_todo.fill(text)
            self.new_todo.press("Enter")

    def toggle(self, text: str) -> None:
        self.page.get_by_label(f"Toggle {text}").click()

    def delete(self, text: str) -> None:
        self.page.get_by_role("button", name=f"Delete {text}").click()

    def logout(self) -> None:
        self.logout_button.click()
