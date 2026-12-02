import asyncio

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from config import TIMER_MEDIUM
from content.lessons import LESSON_ORDER, LESSONS
from handlers.progress import mark_studied
from handlers.ui import card_path, reply_photo, reply_text
from keyboards.main_menu import lesson_step_keyboard
from states.user_states import IntroStates, LessonStates

router = Router(name="lessons")


@router.callback_query(F.data.startswith("lesson:"))
async def lesson_callback(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    if not callback.message:
        return

    parts = callback.data.split(":")
    if len(parts) < 2:
        return

    if parts[1] == "next":
        if len(parts) < 3:
            return
        current_id = parts[2]
        try:
            idx = LESSON_ORDER.index(current_id)
        except ValueError:
            return
        if idx + 1 >= len(LESSON_ORDER):
            await reply_text(
                callback,
                "✅ Это был последний раздел. Откройте главное меню.",
                reply_markup=_main_only_keyboard(),
            )
            return
        lesson_id = LESSON_ORDER[idx + 1]
        step_index = 0
    else:
        lesson_id = parts[1]
        try:
            step_index = int(parts[2]) if len(parts) > 2 else 0
        except ValueError:
            step_index = 0

    if lesson_id not in LESSONS:
        await reply_text(
            callback,
            "Неизвестный раздел. Вернитесь в главное меню.",
            reply_markup=_main_only_keyboard(),
        )
        return

    if await state.get_state() == IntroStates.awaiting_email.state:
        await state.set_state(None)
    await state.set_state(LessonStates.in_lesson)

    meta = LESSONS[lesson_id]
    steps = meta["steps"]
    step_index = max(0, min(step_index, len(steps) - 1))
    step = steps[step_index]

    if step.get("use_timer"):
        await reply_text(
            callback,
            f"⏳ {meta['menu_emoji']} Переход к следующему блоку через несколько секунд…",
        )
        await asyncio.sleep(TIMER_MEDIUM)

    await send_lesson_step(callback, meta, step_index, callback.from_user.id)


async def send_lesson_step(
    callback: CallbackQuery,
    meta: dict,
    step_index: int,
    user_id: int,
) -> None:
    steps = meta["steps"]
    step = steps[step_index]
    lesson_id = meta["id"]
    total = len(steps)
    header = f"{meta['menu_emoji']} <b>{meta['title']}</b> — шаг {step_index + 1}/{total}\n\n"
    is_last = step_index == total - 1

    keyboard = lesson_step_keyboard(
        lesson_id,
        step_index,
        total,
        doc_url=meta["doc_url"] if is_last else None,
        doc_label=meta["doc_label"] if is_last else None,
    )

    card = card_path(lesson_id, step_index)
    if card.is_file():
        caption = header.strip()
        if is_last:
            caption += (
                f"\n\n🔗 Дополнительно: <a href=\"{meta['doc_url']}\">{meta['doc_label']}</a>"
            )
        await reply_photo(callback, str(card), caption, reply_markup=keyboard)
    elif step["kind"] == "photo":
        caption = header + (step.get("caption") or "")
        if is_last:
            caption += f"\n\n🔗 Дополнительно: <a href=\"{meta['doc_url']}\">{meta['doc_label']}</a>"
        await reply_photo(callback, step["photo_url"], caption, reply_markup=keyboard)
    else:
        text = header + step["text"]
        if is_last:
            text += (
                f"\n\n🔗 Рекомендуемая документация: "
                f"<a href=\"{meta['doc_url']}\">{meta['doc_label']}</a>"
            )
        await reply_text(callback, text, reply_markup=keyboard)

    if is_last:
        mark_studied(user_id, lesson_id)


def _main_only_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="nav:main")]
        ]
    )