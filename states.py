from aiogram.fsm.state import State, StatesGroup


class UserState(StatesGroup):
    name = State()


class AuthorState(StatesGroup):
    add_name = State()
    update_id = State()
    update_name = State()
    delete_id = State()


class CategoryState(StatesGroup):
    add_name = State()
    update_id = State()
    update_name = State()
    delete_id = State()


class BookState(StatesGroup):
    update_id = State()
    title = State()
    author_id = State()
    category_id = State()
    delete_id = State()