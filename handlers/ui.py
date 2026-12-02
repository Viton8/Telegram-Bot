from pathlib import Path

from aiogram.types import CallbackQuery, FSInputFile, InlineKeyboardMarkup

ROOT = Path(__file__).resolve().parents[1]


async def reply_text(
    callback: CallbackQuery,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    if not callback.message:
        return
    await callback.message.answer(text, reply_markup=reply_markup)


def card_path(lesson_id: str, step_index: int) -> Path:
    return ROOT / "media" / "cards" / f"{lesson_id}_{step_index:02d}.png"


async def reply_photo(
    callback: CallbackQuery,
    photo: str,
    caption: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    if not callback.message:
        return
    path = Path(photo)
    if not path.is_file():
        path = ROOT / photo
    source = FSInputFile(path) if path.is_file() else photo
    await callback.message.answer_photo(
        source,
        caption=caption,
        reply_markup=reply_markup,
    )