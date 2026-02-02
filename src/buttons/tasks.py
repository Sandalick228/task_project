from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
import src.db_service.tasks as db


main_kb = InlineKeyboardMarkup(
    inline_keyboard=[
    [InlineKeyboardButton(text='Текущие задачи', callback_data='current_tasks'),
    InlineKeyboardButton(text='Выполненные задачи', callback_data='completed_tasks')],
    [InlineKeyboardButton(text='Отметить задачу как выполненную', callback_data='mark_completed_tasks'),
    InlineKeyboardButton(text='Добавить задачу', callback_data='add_task')],
    [InlineKeyboardButton(text='Удалить задачу', callback_data='delete_task')]
    ]
)

back_to_main_kb = InlineKeyboardMarkup(
    inline_keyboard=[
    [InlineKeyboardButton(text='Назад', callback_data='back_to_main')]
    ]
)

async def keyboard_task_delete(tg_id):
    tasks = await db.get_all_tasks(tg_id)
    items = InlineKeyboardBuilder()
    for task in tasks:
        items.row(InlineKeyboardButton(text=task.name, callback_data=f'task_delete_{task.id}'))
    items.row(InlineKeyboardButton(text='◀️ Назад', callback_data='back_to_main'))
    return items.as_markup()

async def is_completed_kb (tg_id):
    tasks = await db.get_current_task_by_user(tg_id)
    items = InlineKeyboardBuilder()
    for task in tasks:
        items.row(InlineKeyboardButton(text=task.name, callback_data=f'task_completed_{task.id}'))
    items.row(InlineKeyboardButton(text='◀️ Назад', callback_data='back_to_main'))
    return items.as_markup()


async def get_task_completion_kb(task_id: int):
    confirm_kb = InlineKeyboardBuilder()
    confirm_kb.row(
        InlineKeyboardButton(
            text="✅ Да, отметить",
            callback_data=f"confirm_complete_{task_id}"
        ),
        InlineKeyboardButton(
            text="❌ Нет, отмена",
            callback_data="complete_task"
        )
    )
    return confirm_kb.as_markup()

async def get_task_delete_kb(task_id: int):
    confirm_kb = InlineKeyboardBuilder()
    confirm_kb.row(
        InlineKeyboardButton(
            text="✅ Да, удалить",
            callback_data=f"confirm_delete_{task_id}"
        ),
        InlineKeyboardButton(
            text="❌ Нет, отмена",
            callback_data="not_delete_task"
        )
    )
    return confirm_kb.as_markup()