"""Step definitions for features/todos.feature."""

from playwright.sync_api import expect
from pytest_bdd import scenarios, then, when

from pages import TodoPage
from tests.support import column, step_text

scenarios("todos.feature")


@when(step_text('I type "{text:q}" into the new todo box'))
def type_new_todo(todo_page: TodoPage, text: str) -> None:
    todo_page.form.text.set_value(text)


@when("I add a todo with generated text", target_fixture="generated_todo")
def add_generated_todo(todo_page: TodoPage) -> str:
    todo_page.form.fill_and_submit()
    return todo_page.form.text.default


@then("the todo list should contain the generated todo")
def list_contains_generated(todo_page: TodoPage, generated_todo: str) -> None:
    expect(todo_page.items.locator("span")).to_have_text([generated_todo])


@when(step_text('I complete "{text:q}"'))
def complete(todo_page: TodoPage, text: str) -> None:
    todo_page.toggle(text)


@when(step_text('I delete "{text:q}"'))
def delete(todo_page: TodoPage, text: str) -> None:
    todo_page.delete(text)


@then("the new todo box should have focus")
def new_todo_focused(todo_page: TodoPage) -> None:
    expect(todo_page.new_todo).to_be_focused()


@then("the new todo box should be empty")
def new_todo_empty(todo_page: TodoPage) -> None:
    expect(todo_page.new_todo).to_be_empty()


@then("the todo list should contain:")
def list_contains(todo_page: TodoPage, datatable) -> None:
    expect(todo_page.items.locator("span")).to_have_text(column(datatable))


@then("the todo list should be empty")
def list_empty(todo_page: TodoPage) -> None:
    expect(todo_page.items).to_have_count(0)


@then(step_text('"{text:q}" should be marked as done'))
def marked_done(todo_page: TodoPage, text: str) -> None:
    expect(todo_page.items.filter(has_text=text)).to_have_class("done")
