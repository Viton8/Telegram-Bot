from aiogram import F, Router
from aiogram.types import CallbackQuery

from config import load_settings
from content.greetings import ABOUT_PROJECT
from handlers.ui import reply_text
from keyboards.main_menu import final_test_keyboard, main_menu_keyboard

router = Router(name="menu")

FINAL_TEST_TEXT = (
    'Вы можете проверить свои знания по теме "Компоненты связи с базами данных. '
    'Компоненты визуализации и управления данными".\n\n'
    "Итоговый тест содержит 12 вопросов по всем четырём разделам лекции.\n\n"
    "Результаты сохраняются в Google Sheets.\n\n"
    "Удачи!"
)


@router.callback_query(F.data == "nav:main")
async def go_main_menu(callback: CallbackQuery) -> None:
    await callback.answer()
    if not callback.message:
        return
    await reply_text(
        callback,
        "📚 <b>Главное меню</b>\n\nВыберите раздел:",
        reply_markup=main_menu_keyboard(),
    )


@router.callback_query(F.data == "menu:about")
async def show_about(callback: CallbackQuery) -> None:
    await callback.answer()
    if not callback.message:
        return
    await reply_text(
        callback,
        ABOUT_PROJECT,
        reply_markup=main_menu_keyboard(),
    )


@router.callback_query(F.data == "menu:final_test")
async def show_final_test(callback: CallbackQuery) -> None:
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

    await reply_text(
        callback,
        FINAL_TEST_TEXT,
        reply_markup=final_test_keyboard(settings.google_form_url),
    )