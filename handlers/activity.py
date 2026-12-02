"""Таймер тишины и блокировка лекции до проверки возраста."""

import asyncio
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware, F, Router
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, TelegramObject

from config import IDLE_TIMEOUT
from handlers.access import is_allowed

router = Router(name="activity")

_tasks: dict[int, asyncio.Task[None]] = {}
_pending: set[int] = set()
_paused: set[int] = set()


def _idle_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Да, продолжить", callback_data="idle:yes")],
            [InlineKeyboardButton(text="Нет, завершить", callback_data="idle:no")],
        ]
    )


def stop(user_id: int) -> None:
    _paused.add(user_id)
    _pending.discard(user_id)
    task = _tasks.pop(user_id, None)
    if task:
        task.cancel()


def touch(bot: Any, chat_id: int, user_id: int) -> None:
    if not is_allowed(user_id):
        return
    _paused.discard(user_id)
    _pending.discard(user_id)
    task = _tasks.pop(user_id, None)
    if task:
        task.cancel()
    _tasks[user_id] = asyncio.create_task(_wait_and_ask(bot, chat_id, user_id))


async def _wait_and_ask(bot: Any, chat_id: int, user_id: int) -> None:
    try:
        await asyncio.sleep(IDLE_TIMEOUT)
    except asyncio.CancelledError:
        raise
    if user_id in _pending or user_id in _paused or not is_allowed(user_id):
        return
    _pending.add(user_id)
    await bot.send_message(
        chat_id,
        "Вы ещё здесь? Продолжаем?",
        reply_markup=_idle_keyboard(),
    )


@router.callback_query(F.data == "idle:yes")
async def idle_yes(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.from_user and callback.message:
        touch(callback.bot, callback.message.chat.id, callback.from_user.id)
    if callback.message:
        await callback.message.answer("Хорошо, продолжаем.")


@router.callback_query(F.data == "idle:no")
async def idle_no(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.from_user:
        stop(callback.from_user.id)
    if callback.message:
        await callback.message.answer("Хорошо. Когда будете готовы, отправьте /start.")


class ActivityMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if isinstance(event, CallbackQuery):
            user = event.from_user
            if user and not is_allowed(user.id):
                await event.answer("Сначала укажите возраст командой /start", show_alert=True)
                return None
            if event.data and event.data.startswith("idle:"):
                return await handler(event, data)
        result = await handler(event, data)
        if isinstance(event, Message) and event.from_user and event.chat:
            touch(event.bot, event.chat.id, event.from_user.id)
        elif isinstance(event, CallbackQuery) and event.from_user and event.message:
            touch(event.bot, event.message.chat.id, event.from_user.id)
        return result
