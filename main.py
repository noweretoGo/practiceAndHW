import asyncio
import os
from decimal import Decimal, InvalidOperation

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject, CommandStart, or_f
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from dotenv import load_dotenv

from service import *
from connect import *
from states import *
from keyboards import main_kb

load_dotenv()

bot = Bot(token=os.getenv("BOT_TOKEN"))

dp = Dispatcher()

def is_number(text):
    return text.isdecimal() and len(text) <= 8 and int(text) > 0

def make_list(rows):
    text = ""
    for row in rows:
        text += f"{row['id']}. {row['name']}\n"
    return text[:4000] or "Список пуст"

HELP = """Книги: /add_book /books /update_book /delete_book
Авторы: /add_author /authors /update_author /delete_author
Категории: /add_category /categories /update_category /delete_category
Профиль: /profile /update_user /delete_user
Отмена: /cancel"""


@dp.message(CommandStart())
async def start_bot(message: Message):
    user_tg = message.from_user
    user = await get_user(user_tg.id)
    if user:
        await message.answer(f"Welcome back {message.from_user.username}\n{HELP}", reply_markup=main_kb)
    else:
        status = await add_user(user_tg.id, user_tg.username, user_tg.full_name)
        if status:
            await message.answer(f"Welcome {message.from_user.username}\n{HELP}", reply_markup=main_kb)
        else:
            await message.answer(f"Start again")

@dp.message(or_f(Command("help"), F.text == "Help"))
async def help_command(message: Message):
    await message.answer(HELP, reply_markup=main_kb)

@dp.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Отменено")


@dp.message(Command("profile"))
async def profile(message: Message):
    user = await get_user(message.from_user.id)
    if user:
        await message.answer(f"Имя: {user[0]['full_name']}\nUsername: {user[0]['username']}")
    else:
        await message.answer("Сначала нажмите /start")

@dp.message(Command("update_user"))
async def update_user_start(message: Message, state: FSMContext):
    await state.set_state(UserState.name)
    await message.answer("Введите новое имя")

@dp.message(Command("delete_user"))
async def delete_user_command(message: Message, state: FSMContext):
    await state.clear()
    if await delete_user(message.from_user.id):
        await message.answer("Профиль удалён")
    else:
        await message.answer("Профиль не найден")

@dp.message(Command("authors"))
async def authors(message: Message):
    await message.answer(make_list(await get_authors()))

@dp.message(Command("add_author"))
async def add_author_start(message: Message, state: FSMContext):
    await state.set_state(AuthorState.add_name)
    await message.answer("Введите имя автора")


@dp.message(Command("update_author"))
async def update_author_start(message: Message, state: FSMContext):
    await state.set_state(AuthorState.update_id)
    await message.answer("Введите id автора\n" + make_list(await get_authors())[:3900])


@dp.message(Command("delete_author"))
async def delete_author_start(message: Message, state: FSMContext):
    await state.set_state(AuthorState.delete_id)
    await message.answer("Введите id автора\n" + make_list(await get_authors())[:3900])

@dp.message(Command("categories"))
async def categories(message: Message):
    await message.answer(make_list(await get_categories()))


@dp.message(Command("add_category"))
async def add_category_start(message: Message, state: FSMContext):
    await state.set_state(CategoryState.add_name)
    await message.answer("Введите название категории")


@dp.message(Command("update_category"))
async def update_category_start(message: Message, state: FSMContext):
    await state.set_state(CategoryState.update_id)
    await message.answer("Введите id категории\n" + make_list(await get_categories())[:3900])

@dp.message(Command("delete_category"))
async def delete_category_start(message: Message, state: FSMContext):
    await state.set_state(CategoryState.delete_id)
    await message.answer("Введите id категории\n" + make_list(await get_categories())[:3900])


@dp.message(Command("books"))
async def books(message: Message):
    text = ""
    for row in await get_books():
        text += f"{row['id']}. {row['title']} - {row['author']} ({row['category']})\n"
    await message.answer(text[:4000] or "Список пуст")

@dp.message(Command("add_book"))
async def add_book_start(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(BookState.title)
    await message.answer("Введите название книги")


@dp.message(Command("update_book"))
async def update_book_start(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(BookState.update_id)
    await message.answer("Введите id книги (список: /books)")


@dp.message(Command("delete_book"))
async def delete_book_start(message: Message, state: FSMContext):
    await state.set_state(BookState.delete_id)
    await message.answer("Введите id книги (список: /books)")

@dp.message(UserState.name, F.text)
async def user_name(message: Message, state: FSMContext):
    if await update_user(message.from_user.id, message.text[:150]):
        await message.answer("Имя изменено")
    else:
        await message.answer("Сначала нажмите /start")
    await state.clear()

@dp.message(AuthorState.add_name, F.text)
async def author_add(message: Message, state: FSMContext):
    status = await add_author(message.text[:100])
    await message.answer("Автор добавлен" if status else "Ошибка")
    await state.clear()

@dp.message(AuthorState.update_id, F.text)
async def author_update_id(message: Message, state: FSMContext):
    if not is_number(message.text):
        await message.answer("Введите число")
        return
    await state.update_data(id=int(message.text))
    await state.set_state(AuthorState.update_name)
    await message.answer("Введите новое имя")


@dp.message(AuthorState.update_name, F.text)
async def author_update(message: Message, state: FSMContext):
    data = await state.get_data()
    status = await update_author(data["id"], message.text[:100])
    await message.answer("Автор изменён" if status else "Автор не найден")
    await state.clear()


@dp.message(AuthorState.delete_id, F.text)
async def author_delete(message: Message, state: FSMContext):
    if not is_number(message.text):
        await message.answer("Введите число")
        return
    status = await delete_author(int(message.text))
    await message.answer("Автор удалён" if status else "Не удалён: нет такого id или у автора есть книги")
    await state.clear()

@dp.message(CategoryState.add_name, F.text)
async def category_add(message: Message, state: FSMContext):
    status = await add_category(message.text[:100])
    await message.answer("Категория добавлена" if status else "Ошибка")
    await state.clear()


@dp.message(CategoryState.update_id, F.text)
async def category_update_id(message: Message, state: FSMContext):
    if not is_number(message.text):
        await message.answer("Введите число")
        return
    await state.update_data(id=int(message.text))
    await state.set_state(CategoryState.update_name)
    await message.answer("Введите новое название")


@dp.message(CategoryState.update_name, F.text)
async def category_update(message: Message, state: FSMContext):
    data = await state.get_data()
    status = await update_category(data["id"], message.text[:100])
    await message.answer("Категория изменена" if status else "Категория не найдена")
    await state.clear()


@dp.message(CategoryState.delete_id, F.text)
async def category_delete(message: Message, state: FSMContext):
    if not is_number(message.text):
        await message.answer("Введите число")
        return
    status = await delete_category(int(message.text))
    await message.answer("Категория удалена" if status else "Не удалена: нет такого id или в ней есть книги")
    await state.clear()

@dp.message(BookState.update_id, F.text)
async def book_update_id(message: Message, state: FSMContext):
    if not is_number(message.text):
        await message.answer("Введите число")
        return
    await state.update_data(book_id=int(message.text))
    await state.set_state(BookState.title)
    await message.answer("Введите новое название")


@dp.message(BookState.title, F.text)
async def book_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text[:200])
    await state.set_state(BookState.author_id)
    await message.answer("Введите id автора\n" + make_list(await get_authors())[:3900])


@dp.message(BookState.author_id, F.text)
async def book_author(message: Message, state: FSMContext):
    if not is_number(message.text):
        await message.answer("Введите число")
        return
    await state.update_data(author_id=int(message.text))
    await state.set_state(BookState.category_id)
    await message.answer("Введите id категории\n" + make_list(await get_categories())[:3900])


@dp.message(BookState.category_id, F.text)
async def book_category(message: Message, state: FSMContext):
    if not is_number(message.text):
        await message.answer("Введите число")
        return
    data = await state.get_data()
    category_id = int(message.text)
    # если есть book_id, значит это изменение, иначе добавление
    if "book_id" in data:
        status = await update_book(data["book_id"], data["title"], data["author_id"], category_id)
    else:
        status = await add_book(data["title"], data["author_id"], category_id)
    await message.answer("Книга сохранена" if status else "Ошибка: проверьте id книги, автора и категории")
    await state.clear()


@dp.message(BookState.delete_id, F.text)
async def book_delete(message: Message, state: FSMContext):
    if not is_number(message.text):
        await message.answer("Введите число")
        return
    status = await delete_book(int(message.text))
    await message.answer("Книга удалена" if status else "Книга не найдена")
    await state.clear()

async def main():
    await create_table()
    print("BOT IS ALIIIIIIVVEEEEE")
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())




