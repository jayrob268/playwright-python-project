from __future__ import annotations

from collections.abc import Mapping

from playwright.sync_api import Locator

from abstract import AbstractForm, AbstractInput
from inputs import TextInput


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
