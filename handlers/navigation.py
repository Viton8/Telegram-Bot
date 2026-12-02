from aiogram import Router
from aiogram.types import CallbackQuery

router = Router(name="navigation")


@router.callback_query()
async def unknown_callback(callback: CallbackQuery) -> None:
    await callback.answer(
        "Действие не распознано. Используйте главное меню.",
        show_alert=True,
    )