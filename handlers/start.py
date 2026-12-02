import asyncio

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import TIMER_SHORT
from content.greetings import GREETING_REACTIONS, pick_greeting
from handlers.access import allow, is_allowed
from handlers.ui import reply_text
from keyboards.main_menu import greeting_keyboard, main_menu_keyboard
from states.user_states import IntroStates

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    if message.from_user and is_allowed(message.from_user.id):
        await state.clear()
        await state.set_state(IntroStates.awaiting_greeting_choice)
        await message.answer(pick_greeting(), reply_markup=greeting_keyboard())
        return
    await state.set_state(IntroStates.awaiting_age)
    await message.answer("Сколько вам лет? Напишите число.")


@router.message(IntroStates.awaiting_age)
async def on_age(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if not text.isdigit():
        await message.answer("Напишите возраст числом, например 18.")
        return
    if int(text) < 18:
        await state.clear()
        await message.answer("Лекция доступна с 18 лет.")
        return
    if message.from_user:
        allow(message.from_user.id)
    await state.set_state(IntroStates.awaiting_greeting_choice)
    await message.answer(pick_greeting(), reply_markup=greeting_keyboard())


@router.callback_query(F.data.startswith("greet:"))
async def on_greeting_choice(callback: CallbackQuery, state: FSMContext) -> None:
    action = callback.data.split(":", 1)[1]
    await callback.answer()

    if action == "start":
        await state.clear()
        if callback.message:
            await reply_text(callback, "🚀 Сейчас откроется главное меню…")
            await asyncio.sleep(TIMER_SHORT)
            text = (
                "🚀 Отлично! Главное меню.\n\n"
                "Выберите раздел лекции."
            )
            await reply_text(callback, text, reply_markup=main_menu_keyboard())
        return

    key = f"greet_{action}"
    reaction = GREETING_REACTIONS.get(key)
    if not reaction or not callback.message:
        return

    await reply_text(
        callback,
        reaction,
        reply_markup=_greeting_followup(),
    )
    await state.set_state(IntroStates.awaiting_greeting_choice)


def _greeting_followup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Начать обучение", callback_data="greet:start")],
            [
                InlineKeyboardButton(text="👋 Привет!", callback_data="greet:hello"),
                InlineKeyboardButton(text="❓ Кто ты?", callback_data="greet:who"),
            ],
        ]
    )