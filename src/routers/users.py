from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from aiogram import Router, F
from aiogram.filters import CommandStart
from src.buttons.tasks import main_kb, back_to_main_kb
import src.states.task as states
import src.db_service.tasks as tasks_db
import src.db_service.users as user_db
import src.buttons.tasks as bt

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await user_db.set_user(message.from_user.id)
    await message.answer("🌟_*Добро пожаловать в TaskMaster!*_🌟",
                         reply_markup=main_kb,
                         parse_mode="Markdown")

@router.callback_query(F.data=="back_to_main")
async def back_to_main(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text("🌟_*Добро пожаловать в TaskMaster!*_🌟",
                                     reply_markup=main_kb,
                                     parse_mode="Markdown")

@router.callback_query(F.data=="current_tasks")
async def get_current_tasks(callback: CallbackQuery):
    tasks_await = await tasks_db.get_current_task_by_user(callback.from_user.id)
    tasks_text = "\n".join(f"{task.name}:\n{task.create_at}\n\n" for task in tasks_await) if tasks_await else "Нет задач"
    await callback.answer('')
    await callback.message.edit_text(
        text=f"📋 *Ваши задачи:*\n\n{tasks_text}",
        reply_markup=back_to_main_kb)

"""ДОБАВЛЕНИЕ ЗАДАЧИ"""
@router.callback_query(F.data == 'add_task')
async def entry_task(callback: CallbackQuery, state: FSMContext):
    await callback.answer('')
    await callback.message.answer('Введите имя задачи',parse_mode="Markdown")
    await state.set_state(states.EntryTaskInKB.entry_name_task)

@router.message(states.EntryTaskInKB.entry_name_task)
async def entry_task_name(message: Message, state: FSMContext):
    task_name = message.text
    await state.update_data(task_name=task_name)
    await message.answer('Введите задачу')
    await state.set_state(states.EntryTaskInKB.entry_task)

@router.message(states.EntryTaskInKB.entry_task)
async def entry_task_ok(message: Message, state: FSMContext):
    task = message.text
    data = await state.get_data()
    task_name = data.get('task_name')
    tg_id = message.from_user.id
    await tasks_db.add_task_with_user(tg_id, task_name, task)
    await message.answer("Задача успешно отмечена!", show_alert=True)
    await message.answer("✅ Задача успешно добавлена!", parse_mode="Markdown")
    await state.clear()

"""ВЫПОЛНЕННЫЕ ЗАДАЧИ"""
@router.callback_query(F.data=="completed_tasks")
async def not_get_current_task_by_user(callback: CallbackQuery):
     tasks = await tasks_db.not_get_current_task_by_user(callback.from_user.id)
     tasks_text = "\n".join(f"{task.name}" for task in tasks) if tasks else "Нет задач"
     await callback.answer('')
     await callback.message.edit_text(
         text=f"📋 *Выполненные задачи:*\n\n{tasks_text}",
         reply_markup=back_to_main_kb,
         parse_mode="Markdown")

@router.callback_query(F.data=="mark_completed_tasks")
async def completed_tasks(callback: CallbackQuery):
    tg_id = callback.from_user.id
    await callback.answer('')
    await callback.message.edit_text(
        text="📋 *Выберите задачу которую необходимо отметить выполненной:*",
        reply_markup = await bt.is_completed_kb(tg_id),
        parse_mode="Markdown")

@router.callback_query(F.data.startswith("task_completed_"))
async def process_task_completed(callback: CallbackQuery):
    task_id = int(callback.data.replace("task_completed_", ""))
    await callback.answer()
    await callback.message.edit_text(
        text=f"❓ *Вы уверены, что хотите отметить задачу, как выполненную? #{task_id}?*",
        reply_markup=await bt.get_task_completion_kb(task_id),
        parse_mode="Markdown"
    )

@router.callback_query(F.data.startswith("confirm_complete_"))
async def confirm_task_completed(callback: CallbackQuery):
    task_id = int(callback.data.replace("confirm_complete_", ""))
    await tasks_db.complete_task_method(task_id=task_id)
    await callback.answer("Задача успешно отмечена!", show_alert=True)
    await callback.message.edit_text(
        text=f"🗑✅*Задача #{task_id} успешно отмечена*",
        reply_markup=back_to_main_kb,
        parse_mode="Markdown"
    )

"""УДАЛЕНИЕ ЗАДАЧ"""

@router.callback_query(F.data=="not_delete_task")
@router.callback_query(F.data=="delete_task")
async def delete_task(callback: CallbackQuery):
    tg_id = callback.from_user.id
    await callback.answer('')
    await callback.message.edit_text(
        text="📋 *Выберите задачу которую необходимо удалить:*",
        reply_markup = await bt.keyboard_task_delete(tg_id),
        parse_mode="Markdown")

@router.callback_query(F.data.startswith("task_delete_"))
async def process_task_delete(callback: CallbackQuery):
    task_id = int(callback.data.replace("task_delete_", ""))
    await callback.answer()
    await callback.message.edit_text(
        text=f"❓ *Вы уверены, что хотите удалить задачу #{task_id}?*",
        reply_markup = await bt.get_task_delete_kb(task_id),
        parse_mode="Markdown"
    )

@router.callback_query(F.data.startswith("confirm_delete_"))
async def confirm_task_deletion(callback: CallbackQuery):
    task_id = int(callback.data.replace("confirm_delete_", ""))
    await tasks_db.delete_task(task_id=task_id)
    await callback.answer("Задача успешно удалена!", show_alert=True)
    await callback.message.edit_text(
        text=f"🗑️ *Задача #{task_id} успешно удалена*",
        reply_markup=back_to_main_kb,
        parse_mode="Markdown"
    )



