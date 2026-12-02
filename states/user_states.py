from aiogram.fsm.state import State, StatesGroup


class IntroStates(StatesGroup):
    awaiting_age = State()
    awaiting_greeting_choice = State()
    awaiting_email = State()


class LessonStates(StatesGroup):
    in_lesson = State()