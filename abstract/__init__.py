"""Abstract base classes for building page objects on top of Playwright."""

from .abstract_action import AbstractAction
from .abstract_form import AbstractForm
from .abstract_input import AbstractInput
from .abstract_page import AbstractPage

__all__ = ["AbstractAction", "AbstractForm", "AbstractInput", "AbstractPage"]
