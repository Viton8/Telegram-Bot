import logging
import re

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import load_settings
from content.greetings import ABOUT_PROJECT
from handlers.mailer import MailDeliveryError, MailNotConfigured, send_form_link
from handlers.ui import reply_text
from keyboards.main_menu import final_test_keyboard, main_menu_keyboard
from states.user_states import IntroStates

router = Router(name="menu")
logger = logging.getLogger(__name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

FINAL_TEST_TEXT = (
    'Вы можете проверить свои знания по теме "Компоненты связи с базами данных. '
    'Компоненты визуализации и управления данными".\n\n'
    "Итоговый тест содержит 12 вопросов по всем четырём разделам лекции.\n\n"
    "Результаты сохраняются в Google Sheets.\n\n"
    "Удачи!"
)


@router.callback_query(F.data == "nav:main")
async def go_main_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    if not callback.message:
        return
    await state.set_state(None)
    await reply_text(
        callback,
        "📚 <b>Главное меню</b>\n\nВыберите раздел:",
        reply_markup=main_menu_keyboard(),
    )


@router.callback_query(F.data == "menu:about")
async def show_about(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    if not callback.message:
        return
    await state.set_state(None)
    await reply_text(
        callback,
        ABOUT_PROJECT,
        reply_markup=main_menu_keyboard(),
    )


@router.callback_query(F.data == "menu:final_test")
async def show_final_test(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    if not callback.message:
        return

    settings = load_settings()
    if not settings.google_form_url:
        await reply_text(
            callback,
            FINAL_TEST_TEXT
            + "\n\nℹ️ Ссылка на тест не настроена. Добавьте <code>GOOGLE_FORM_URL</code> в <code>.env</code> "
            "(см. README).",
            reply_markup=main_menu_keyboard(),
        )
        return

    await state.set_state(IntroStates.awaiting_email)
    await reply_text(
        callback,
        FINAL_TEST_TEXT + "\n\nНапишите адрес электронной почты, на который отправить ссылку.",
    )


@router.message(IntroStates.awaiting_email)
async def on_test_email(message: Message, state: FSMContext) -> None:
    email = (message.text or "").strip()
    if not EMAIL_RE.fullmatch(email):
        await message.answer("Это не похоже на адрес почты. Пример: name@example.com")
        return

    settings = load_settings()
    form_url = settings.google_form_url
    try:
        await send_form_link(settings, email)
    except MailNotConfigured:
        await state.set_state(None)
        text = (
            "Отправка через Google Apps Script не настроена. Добавьте "
            "<code>GOOGLE_SCRIPT_URL</code> и <code>GOOGLE_SCRIPT_TOKEN</code> "
            "(см. README). Ссылку можно открыть кнопкой ниже."
        )
        markup = final_test_keyboard(form_url) if form_url else main_menu_keyboard()
        await message.answer(text, reply_markup=markup)
        return
    except MailDeliveryError:
        logger.exception("Не удалось отправить ссылку на тест")
        await state.set_state(None)
        text = "Не удалось отправить письмо. Ссылку можно открыть кнопкой ниже."
        markup = final_test_keyboard(form_url) if form_url else main_menu_keyboard()
        await message.answer(text, reply_markup=markup)
        return

    await state.set_state(None)
    await message.answer(f"Ссылка отправлена на {email}.")
