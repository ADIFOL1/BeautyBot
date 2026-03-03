import asyncio
from aiogram import Router, F, types
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import FSInputFile
import db
import kb
import sheets
from config import ADMIN_ID

router = Router()

class AppointmentState(StatesGroup):
    waiting_for_name = State()
    waiting_for_contact = State()

class ConsultationState(StatesGroup):
    waiting_for_question = State()
    waiting_for_contact = State()

router = Router()

@router.message(CommandStart())
async def cmd_start(message: types.Message):
    await db.add_user(message.from_user.id)
    
    # Обновляем статистику в фоне
    async def update_stats_bg():
        stats = await db.get_statistics()
        await sheets.update_statistics(*stats)
    asyncio.create_task(update_stats_bg())
    
    # Теперь бонус доступен всегда, проверка на is_played убрана
    text = (
        "Мур-мяу... весна начинается с приятных неожиданностей 🌸\n"
        "Сегодня вам полагается особенный бонус.\nНажмите кнопку и узнайте, какой именно 🎲"
    )
    await message.answer(text, reply_markup=kb.get_start_keyboard())

@router.message(F.text == "🔙 Назад", StateFilter("*"))
async def handle_cancel(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is not None:
        await state.clear()
    await message.answer("Вы вернулись в главное меню.", reply_markup=kb.get_main_keyboard())

@router.message(F.text == "Бросить кубик удачи...")
async def throw_dice(message: types.Message):
    # Отправляем кубик
    await message.answer_dice(emoji="🎲")
    
    # Ждем 4 секунды (время анимации)
    await asyncio.sleep(4)
    
    # Отправляем сообщение о выигрыше
    win_text = (
        "🎉 Ура! Вам повезло! Сегодня весна на вашей стороне 🌷\n\n"
        "Вы получаете:\n"
        "💎 500 рублей на услуги нашей студии\n\n"
        "Бонус закреплён за вами и действует в течение 2-х месяцев.\n\n"
        "Используйте его при записи и позвольте себе немного больше ✨"
    )
    await message.answer(win_text, reply_markup=kb.get_main_keyboard())

@router.message(F.text == "📅 Записаться")
async def process_appointment(message: types.Message, state: FSMContext):
    await state.set_state(AppointmentState.waiting_for_name)
    await message.answer(
        "Отличное решение 🌷\nЧтобы закрепить бонус, оставьте, пожалуйста, имя.",
        reply_markup=kb.get_cancel_keyboard()
    )

@router.callback_query(F.data == "btn_services_book")
async def process_appointment_callback(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.delete()
    await state.set_state(AppointmentState.waiting_for_name)
    await callback.message.answer(
        "Отличное решение 🌷\nЧтобы закрепить бонус, оставьте, пожалуйста, имя.",
        reply_markup=kb.get_cancel_keyboard()
    )

@router.message(AppointmentState.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AppointmentState.waiting_for_contact)
    await message.answer(
        "Спасибо! Теперь отправьте номер телефона или нажмите кнопку ниже.",
        reply_markup=kb.get_contact_keyboard()
    )

@router.message(AppointmentState.waiting_for_contact)
async def process_contact(message: types.Message, state: FSMContext):
    data = await state.get_data()
    user_name = data.get("name", "Не указано")
    
    tg_name = message.from_user.first_name
    if message.from_user.last_name:
        tg_name += f" {message.from_user.last_name}"
    
    if message.contact:
        phone = message.contact.phone_number
    else:
        phone = message.text
        
    # Сохраняем номер телефона
    await db.update_user_phone(message.from_user.id, phone)
    
    # Уведомляем администратора о лидя
    admin_text = (
        f"🔥 НОВАЯ ЗАЯВКА ПО ЗАПИСИ\n\n"
        f"Имя по записи: {user_name}\n"
        f"Имя (telegram): {tg_name}\n"
        f"Телефон: {phone}\n"
        f"<a href=\"tg://user?id={message.from_user.id}\">Открыть профиль клиента</a>"
    )
    
    # Сохраняем в Google Таблицу в фоне
    asyncio.create_task(sheets.add_appointment(user_name, phone, message.from_user.id))
    
    try:
        await message.bot.send_message(chat_id=ADMIN_ID, text=admin_text, parse_mode='HTML')
    except Exception as e:
        pass
        
    await state.clear()
    
    video = FSInputFile("vid1.mp4")
    caption_text = "Спасибо 💖\nАдминистратор свяжется с вами в ближайшее время и подберёт удобное время для визита.\nВаш бонус 500 ₽ сохранён."
    await message.answer_video(
        video=video, 
        caption=caption_text, 
        reply_markup=kb.get_main_keyboard()
    )

@router.message(F.text == "❤️ О нас")
async def about_us(message: types.Message):
    about_text = (
        "Mommy Boss — студия гладкой кожи и тела в Челябинске ✨\n\n"
        "Здесь про заботу, безопасность и результат,\n"
        "который видно и чувствуется.\n\n"
        "Наши услуги:\n"
        "▫️ Лазерная эпиляция(без боли и ожогов)\n"
        "▫️ Шугаринг\n"
        "▫️ LPG-массаж тела\n"
        "▫️ Уход за кожей лица (чистки, комплексные уходовые процедуры)\n"
        "▫️ Косметический массаж лица\n\n"
        "Почему выбирают нас:\n"
        "✔️ Команда сертифицированных мастеров\n"
        "✔️ Индивидуальный подбор процедур\n"
        "✔️ Чисто, спокойно и без навязывания\n\n"
        "С вами работает команда опытных мастеров\n"
        "под контролем врача-косметолога.\n\n"
        "Мы ВКОНТАКТЕ: https://vk.me/bichok_lips\n\n"
        "📍Адрес : г.Челябинск, ул.40-летия Победы,28\n\n"
        "+7 (962) 486-57-15"
    )
    from aiogram.types import FSInputFile
    photo = FSInputFile("about_us_img.png")
    await message.answer_photo(photo=photo, caption=about_text, reply_markup=kb.get_main_keyboard())

@router.message(F.text == "✨ Услуги студии")
async def services(message: types.Message):
    services_text = (
        "Мур-мяу… здесь начинается забота о вашей коже и теле 🐾\n\n"
        "В Mommy Boss мы работаем в направлениях ухода, восстановления и коррекции — аккуратно, профессионально и с видимым результатом.\n\n"
        "Вы можете использовать бонус на любую из процедур 💎\n"
        "🌿 Уход и восстановление кожи лица\n"
        "— Чистка лица (ультразвуковая, механическая, detox-комбинированная)\n"
        "— Профессиональные уходовые программы\n\n"
        "Стоимость чистки лица — от 2 000 ₽\n\n"
        "✨ Лифтинг и омоложение\n"
        "— RF-лифтинг\n"
        "— Косметический лифтинг\n"
        "— Лифтинг-массаж лица\n"
        "Процедуры направлены на тонус, упругость и свежесть кожи.\n\n"
        "Стоимость от 1 500 ₽\n\n"
        "🔥 Коррекция тела\n"
        "— LPG-массаж\n\n"
        "Стоимость LPG-массажа — от 1 200 ₽\n\n"
        "🌸 Удаление волос\n"
        "— Шугаринг\n"
        "— Лазерная эпиляция\n\n"
        "💎 Ваш бонус 500 ₽ уже уменьшает стоимость визита."
    )
    video = FSInputFile("vid2.mp4")
    await message.answer_video(video=video, caption=services_text, reply_markup=kb.get_services_keyboard())

@router.callback_query(F.data == "btn_services_price")
async def process_prices_callback(callback: types.CallbackQuery):
    await callback.message.delete()
    price_text = (
        "Вот актуальный прайс наших услуг.\n"
        "(Без учета бонусов)\n\n"
        "Ваш бонус 500 ₽ можно применить к любой процедуре ✨\n"
        "Если хотите, мы поможем подобрать оптимальный вариант именно для вас."
    )
    
    from aiogram.types import FSInputFile, InputMediaPhoto
    media = []
    # Прикрепляем фотки от 1.jpg до 9.jpg
    for i in range(1, 10):
        try:
            # Для первой фотки прикрепляем текст
            if i == 1:
                media.append(InputMediaPhoto(media=FSInputFile(f"{i}.jpg"), caption=price_text))
            else:
                media.append(InputMediaPhoto(media=FSInputFile(f"{i}.jpg")))
        except Exception:
            pass
            
    if media:
        await callback.message.answer_media_group(media=media)
        await callback.message.answer("Записаться на подходящую процедуру:", reply_markup=kb.get_prices_keyboard())
    else:
        # Если фоток нет, отправляем просто текст
        await callback.message.answer(price_text, reply_markup=kb.get_prices_keyboard())

@router.message(F.text == "💬 Нужна консультация")
async def consultation(message: types.Message, state: FSMContext):
    await state.set_state(ConsultationState.waiting_for_question)
    await message.answer(
        "Напишите свой вопрос, и наш администратор поможет подобрать услугу и расскажет, как лучше использовать ваш бонус 🌿",
        reply_markup=kb.get_cancel_keyboard()
    )

@router.message(ConsultationState.waiting_for_question)
async def process_consultation_question(message: types.Message, state: FSMContext):
    await state.update_data(question=message.text)
    await state.set_state(ConsultationState.waiting_for_contact)
    await message.answer(
        "Отлично! Теперь отправьте ваш номер телефона, чтобы мы могли с вами связаться.",
        reply_markup=kb.get_contact_keyboard()
    )

@router.message(ConsultationState.waiting_for_contact)
async def process_consultation_contact(message: types.Message, state: FSMContext):
    data = await state.get_data()
    question = data.get("question", "Без вопроса")
    
    tg_name = message.from_user.first_name
    if message.from_user.last_name:
        tg_name += f" {message.from_user.last_name}"
    
    if message.contact:
        phone = message.contact.phone_number
    else:
        phone = message.text
        
    # Сохраняем номер телефона
    await db.update_user_phone(message.from_user.id, phone)
    
    # Уведомляем администратора о вопросе
    admin_text = (
        f"❓ НОВЫЙ ВОПРОС (Консультация)\n\n"
        f"Имя (telegram): {tg_name}\n"
        f"Телефон: {phone}\n"
        f"Вопрос: {question}\n"
        f"<a href=\"tg://user?id={message.from_user.id}\">Открыть профиль клиента</a>"
    )
    
    # Сохраняем в Google Таблицу в фоне
    asyncio.create_task(sheets.add_consultation(tg_name, message.from_user.id, question))
    
    try:
        await message.bot.send_message(chat_id=ADMIN_ID, text=admin_text, parse_mode='HTML')
    except Exception as e:
        pass
        
    await state.clear()
    await message.answer(
        "Спасибо 💖\nВаш вопрос отправлен администратору, с вами свяжутся в ближайшее время.", 
        reply_markup=kb.get_main_keyboard()
    )
