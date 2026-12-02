"""Допуск к лекции: возраст 18+ хранится, пока запущен процесс."""

_allowed: set[int] = set()


def is_allowed(user_id: int) -> bool:
    return user_id in _allowed


def allow(user_id: int) -> None:
    _allowed.add(user_id)
