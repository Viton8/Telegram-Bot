import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str
    google_form_url: str | None


def load_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise ValueError(
            "BOT_TOKEN не задан. Скопируйте .env.example в .env и укажите токен от @BotFather."
        )
    form_url = os.getenv("GOOGLE_FORM_URL", "").strip() or None
    return Settings(bot_token=token, google_form_url=form_url)


# Задержки переходов (секунды)
TIMER_SHORT = 3
IDLE_TIMEOUT = 180
TIMER_MEDIUM = 4
TIMER_LONG = 5

ALL_LESSON_IDS = ("db_connect", "data_ops", "visualization", "integration")