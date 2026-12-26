import asyncio
import os
from decimal import Decimal, InvalidOperation

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject, CommandStart, or_f
from aiogram.types import Message
from dotenv import load_dotenv

from service import *
from connect import *
from keyboards import main_kb

load_dotenv()

bot = Bot(token=os.getenv("BOT_TOKEN"))

dp = Dispatcher()

def is_number(text):
    return text.isdecimal() and len(text) <= 8 and int(text) > 0

HELP = """Команды:
/profile - профиль и баланс
/history - последние 10 операций
/deposit 500 зарплата - доход
/withdraw 100 еда - расход
/goal - список целей и долгов
/goal goal 5000 Ноутбук - новая цель
/goal debt 1000 Долг Али - новый долг
/pogoshenia 1 200 - внести 200 в цель/долг №1
/help - помощь"""

def parse_amount(text):
    try:
        amount = Decimal(text.replace(",", "."))
        if not amount.is_finite() or amount >= 10**9:
            return None
        amount = amount.quantize(Decimal("0.01"))
    except InvalidOperation:
        return None
    return amount if amount > 0 else None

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

@dp.message(or_f(Command("profile"),F.text == "Profile"))
async def profile(message: Message):
    user = await get_user(message.from_user.id)
    if user:
        balance = await get_balance(message.from_user.id)
        await message.answer(f"Имя: {user['full_name']}\nБаланс: {balance}")
    else:
        await message.answer("Сначала нажмите /start")

@dp.message(or_f(Command("history"),F.text == "History"))
async def history(message: Message):
    rows = await get_history(message.from_user.id)
    if not rows:
        await message.answer("История пуста")
        return
    text = ""
    for row in rows:
        text += f"{row['type']}: {row['amount']} {row['comment'][:100]}\n"
    await message.answer(text)

@dp.message(Command("deposit"))
async def deposit(message: Message):
    if not await get_user(message.from_user.id):
        await message.answer("Сначала нажмите /start")
        return
    parts = message.text.split(maxsplit=2)  # /deposit 500 зарплата
    if len(parts) < 2 or not is_number(parts[1]):
        await message.answer("Пример: /deposit 500 зарплата")
        return
    comment = parts[2] if len(parts) == 3 else ""
    if await add_transaction(message.from_user.id, "deposit", int(parts[1]), comment):
        await message.answer("Доход сохранён")
    else:
        await message.answer("Ошибка, попробуйте ещё раз")

@dp.message(Command("withdraw"))
async def withdraw(message: Message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2 or not is_number(parts[1]):
        await message.answer("Пример: /withdraw 100 еда")
        return
    amount = int(parts[1])
    if await get_balance(message.from_user.id) < amount:
        await message.answer("Недостаточно денег")
        return
    comment = parts[2] if len(parts) == 3 else ""
    if await add_transaction(message.from_user.id, "withdraw", amount, comment):
        await message.answer("Расход сохранён")
    else:
        await message.answer("Ошибка, попробуйте ещё раз")


@dp.message(Command("goal"))
async def goal(message: Message):
    if not await get_user(message.from_user.id):
        await message.answer("Сначала нажмите /start")
        return
    parts = message.text.split(maxsplit=3)  # /goal goal 5000 Ноутбук

    if len(parts) == 1:
        rows = await get_goals(message.from_user.id)
        if not rows:
            await message.answer("Целей и долгов нет")
            return
        text = ""
        for row in rows:
            text += f"№{row['id']} {row['type']} {row['title']}: {row['paid']} из {row['amount']}\n"
        await message.answer(text[:4000])
        return

    if len(parts) < 4 or parts[1] not in ["goal", "debt"] or not is_number(parts[2]):
        await message.answer("Пример: /goal goal 5000 Ноутбук")
        return
    if await add_goal(message.from_user.id, parts[1], int(parts[2]), parts[3][:100]):
        await message.answer("Добавлено")
    else:
        await message.answer("Ошибка, попробуйте ещё раз")

@dp.message(Command("pogoshenia"))
async def pogoshenia(message: Message):
    parts = message.text.split()  # /pogoshenia 1 200
    if len(parts) != 3 or not is_number(parts[1]) or not is_number(parts[2]):
        await message.answer("Пример: /pogoshenia 1 200")
        return
    goal_id = int(parts[1])
    amount = int(parts[2])

    row = await get_goal(goal_id, message.from_user.id)
    if not row:
        await message.answer("Такой цели или долга нет")
        return
    if amount > row["amount"] - row["paid"]:
        await message.answer(f"Осталось внести только {row['amount'] - row['paid']}")
        return
    if await get_balance(message.from_user.id) < amount:
        await message.answer("Недостаточно денег")
        return

    if await add_transaction(message.from_user.id, "withdraw", amount, f"Погашение: {row['title']}"):
        await update_goal(goal_id, amount)
        await message.answer("Оплата внесена")
    else:
        await message.answer("Ошибка, попробуйте ещё раз")

async def main():
    await create_table()
    print("BOT IS ALIIIIIIVVEEEEE")
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())




