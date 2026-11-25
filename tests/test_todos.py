from playwright.sync_api import expect

from pages import TodoPage


def test_new_todo_input_is_focused(todo_page: TodoPage) -> None:
    expect(todo_page.new_todo).to_be_focused()


def test_add_todos(todo_page: TodoPage) -> None:
    todo_page.add("Buy milk", "Write tests")

    expect(todo_page.items).to_have_count(2)
    expect(todo_page.items).to_have_text(["Buy milk Delete", "Write tests Delete"])
    expect(todo_page.count).to_have_text("2 items left")
    expect(todo_page.new_todo).to_be_empty()


def test_blank_todo_is_ignored(todo_page: TodoPage) -> None:
    todo_page.add("   ")

    expect(todo_page.items).to_have_count(0)


def test_complete_todo(todo_page: TodoPage) -> None:
    todo_page.add("Buy milk", "Write tests")
    todo_page.toggle("Buy milk")

    expect(todo_page.items.first).to_have_class("done")
    expect(todo_page.count).to_have_text("1 item left")


def test_delete_todo(todo_page: TodoPage) -> None:
    todo_page.add("Buy milk", "Write tests")
    todo_page.delete("Buy milk")

    expect(todo_page.items).to_have_count(1)
    expect(todo_page.items.first).to_contain_text("Write tests")
    expect(todo_page.count).to_have_text("1 item left")
