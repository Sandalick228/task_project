from aiogram.fsm.state import StatesGroup, State


class EntryTaskInKB(StatesGroup):
    entry_name_task = State()
    entry_task = State()

class CompTask(StatesGroup):
    compile_task = State()
    compile_task_1 = State()

class DelTask(StatesGroup):
    del_task = State()
    del_task_1 = State()
