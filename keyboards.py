from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="History"), KeyboardButton(text="Profile")],
        [KeyboardButton(text="Help")],
    ],
    resize_keyboard=True,
)