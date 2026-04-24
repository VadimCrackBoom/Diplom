from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool
from .config import DATABASE_URL, ENVIRONMENT

# Настройка движка
engine_kwargs = {
    "echo": ENVIRONMENT == "development",
}

# Для SQLite нужен особый подход
if "sqlite" in DATABASE_URL:
    engine_kwargs["poolclass"] = NullPool
    engine = create_async_engine(DATABASE_URL, **engine_kwargs)
else:
    engine = create_async_engine(DATABASE_URL, **engine_kwargs)

# Фабрика сессий
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


# Базовый класс для моделей
class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncSession:
    """
    Зависимость для получения сессии БД.
    Используется в FastAPI эндпоинтах.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """
    Инициализация базы данных: создание таблиц и администратора по умолчанию.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    from .models import Admin
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    async with AsyncSessionLocal() as session:
        from sqlalchemy import select

        # Проверяем, существует ли администратор
        result = await session.execute(
            select(Admin).where(Admin.username == "admin")
        )
        admin = result.scalar_one_or_none()

        if not admin:
            from .config import DEFAULT_ADMIN_USERNAME, DEFAULT_ADMIN_PASSWORD

            admin = Admin(
                username=DEFAULT_ADMIN_USERNAME,
                hashed_password=pwd_context.hash(DEFAULT_ADMIN_PASSWORD),
                is_active=True
            )
            session.add(admin)
            await session.commit()