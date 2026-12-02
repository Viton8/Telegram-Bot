from aiogram.fsm.state import State, StatesGroup


class IntroStates(StatesGroup):
    awaiting_age = State()
    awaiting_greeting_choice = State()


class LessonStates(StatesGroup):
    in_lesson = State()