from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from content.lessons import LESSON_ORDER, lesson_menu_label


def greeting_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="👋 Привет!", callback_data="greet:hello"),
                InlineKeyboardButton(text="❓ Кто ты?", callback_data="greet:who"),
            ],
            [InlineKeyboardButton(text="🚀 Начать обучение", callback_data="greet:start")],
        ]
    )


def main_menu_keyboard() -> InlineKeyboardMarkup:
    rows = []
    for lid in LESSON_ORDER:
        rows.append(
            [InlineKeyboardButton(text=lesson_menu_label(lid), callback_data=f"lesson:{lid}:0")]
        )
    rows.append(
        [InlineKeyboardButton(text="📝 Итоговое тестирование", callback_data="menu:final_test")]
    )
    rows.append([InlineKeyboardButton(text="ℹ️ О проекте", callback_data="menu:about")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_to_main_menu_row() -> list[InlineKeyboardButton]:
    return [InlineKeyboardButton(text="🏠 Главное меню", callback_data="nav:main")]


def lesson_step_keyboard(
    lesson_id: str,
    step_index: int,
    total_steps: int,
    *,
    doc_url: str | None = None,
    doc_label: str | None = None,
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    nav_row: list[InlineKeyboardButton] = []
    is_last = step_index >= total_steps - 1

    if step_index > 0:
        nav_row.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"lesson:{lesson_id}:{step_index - 1}",
            )
        )
    if step_index < total_steps - 1:
        nav_row.append(
            InlineKeyboardButton(
                text="Далее ➡️",
                callback_data=f"lesson:{lesson_id}:{step_index + 1}",
            )
        )
    elif is_last and lesson_id != LESSON_ORDER[-1]:
        nav_row.append(
            InlineKeyboardButton(
                text="➡️ Следующий раздел",
                callback_data=f"lesson:next:{lesson_id}",
            )
        )

    if nav_row:
        rows.append(nav_row)

    if is_last and doc_url and doc_label:
        rows.append([InlineKeyboardButton(text=f"🔗 {doc_label}", url=doc_url)])

    rows.append(
        [
            InlineKeyboardButton(
                text="🔄 Сначала раздела",
                callback_data=f"lesson:{lesson_id}:0",
            )
        ]
    )
    rows.append(back_to_main_menu_row())
    return InlineKeyboardMarkup(inline_keyboard=rows)


def final_test_keyboard(form_url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Пройти тестирование", url=form_url)],
            back_to_main_menu_row(),
        ]
    )