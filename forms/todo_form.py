from __future__ import annotations

from collections.abc import Mapping
from typing import Optional

from faker import Faker
from playwright.sync_api import Locator

from abstract import AbstractForm, AbstractInput
from inputs import TextInput


class TodoForm(AbstractForm):
    """The "new todo" form: a single ``text`` field, submitted with Enter.

    ``text`` has a Faker default, so ``fill_and_submit()`` with no data adds a made-up todo.
    """

    def __init__(self, root: Locator, faker: Optional[Faker] = None) -> None:
        super().__init__(root, faker)
        self.text = TextInput(root.get_by_label("New todo"), default=self.faker.catch_phrase())

    @property
    def fields(self) -> Mapping[str, AbstractInput]:
        return {"text": self.text}

    def submit(self) -> None:
        self.text.locator.press("Enter")
