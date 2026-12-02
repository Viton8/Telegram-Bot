from aiogram.types import CallbackQuery, InlineKeyboardMarkup


async def reply_text(
    callback: CallbackQuery,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    if not callback.message:
        return
    await callback.message.answer(text, reply_markup=reply_markup)


async def reply_photo(
    callback: CallbackQuery,
    photo_url: str,
    caption: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    if not callback.message:
        return
    await callback.message.answer_photo(
        photo_url,
        caption=caption,
        reply_markup=reply_markup,
    )