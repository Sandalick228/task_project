from sqlalchemy import select

from src.database import async_session
from src.models.users import User


async def set_user(tg_id):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if not user:
            user = User(
                tg_id=tg_id
            )
            session.add(user)
            await session.commit()
        return user
