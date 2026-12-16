"""Forms built on ``abstract.AbstractForm``, one class per file."""

from .demo_login_form import DemoLoginForm
from .login_form import LoginForm
from .person_account_form import BLANK_AREA, PersonAccountForm
from .todo_form import TodoForm

__all__ = ["BLANK_AREA", "DemoLoginForm", "LoginForm", "PersonAccountForm", "TodoForm"]
