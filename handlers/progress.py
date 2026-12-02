"""Учёт прогресса: изученные разделы (последний шаг каждого раздела)."""

_lessons_studied: dict[int, set[str]] = {}


def get_studied(user_id: int) -> set[str]:
    return _lessons_studied.setdefault(user_id, set())


def mark_studied(user_id: int, lesson_id: str) -> None:
    get_studied(user_id).add(lesson_id)