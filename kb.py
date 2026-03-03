from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_start_keyboard() -> ReplyKeyboardMarkup:
    # Клавиатура для новых пользователей (не играли в кубик)
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Бросить кубик удачи...")]
        ],
        resize_keyboard=True
    )

def get_main_keyboard() -> ReplyKeyboardMarkup:
    # Главное меню
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❤️ О нас"), KeyboardButton(text="✨ Услуги студии")],
            [KeyboardButton(text="📅 Записаться")],
            [KeyboardButton(text="💬 Нужна консультация")]
        ],
        resize_keyboard=True
    )

def get_contact_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Отправить контакт", request_contact=True)],
            [KeyboardButton(text="🔙 Назад")]
        ],
        resize_keyboard=True
    )

def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔙 Назад")]
        ],
        resize_keyboard=True
    )

def get_services_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Записаться", callback_data="btn_services_book")],
            [InlineKeyboardButton(text="Узнать стоимость", callback_data="btn_services_price")]
        ]
    )

def get_prices_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Записаться", callback_data="btn_services_book")]
        ]
    )
