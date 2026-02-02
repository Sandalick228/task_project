from sqlalchemy import select, update, delete, insert
from src.database import async_session
from src.models.tasks import Task
from src.models.users import User
import traceback

async def get_all_tasks(tg_id: int):
        async with async_session() as session:
            user_result = await session.scalar(
                select(User.id).where(User.tg_id == tg_id)
            )
            tasks_result = await session.scalars(
                select(Task).where(Task.user_id == user_result)
            )
            return tasks_result.all()

async def get_current_task_by_user(tg_id):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        tasks = await session.scalars(select(Task).where(Task.user_id == user.id, Task.is_completed.is_(False)))
        return tasks.all()

async def not_get_current_task_by_user(tg_id):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        tasks = await session.scalars(select(Task).where(Task.user_id == user.id, Task.is_completed.is_(True)))
        return tasks.all()

async def add_task_with_user(tg_id: int, task_name: str, task: str):
    async with async_session() as session:
        user_id = await session.scalar(select(User.id).where(User.tg_id == tg_id))
        await session.execute(insert(Task).values(user_id=user_id,name=task_name,create_at=task))
        await session.commit()


async def complete_task(task_id: int):
    async with async_session() as session:
        await session.execute(update(Task).where(Task.id == task_id).values(is_completed=True))
        await session.commit()


async def delete_task_method(task_id: int):
    async with async_session() as session:
        await session.execute(delete(Task).where(Task.id == task_id))
        await session.commit()

def key_board_task():
    with async_session() as session:
        all_task = session.query(Task).all()
        return all_task

async def complete_task_method(task_id: int) -> None:
    async with async_session() as session:
        stmt = update(Task).where(
            Task.id == task_id).values(is_completed=True)
        await session.execute(stmt)
        await session.commit()


async def delete_task(task_id: int) -> None:
    async with async_session() as session:
        query = delete(Task).where(
            Task.id == task_id
        )
        await session.execute(query)
        await session.commit()
















