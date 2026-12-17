from collections.abc import Generator

from sqlalchemy.orm import Session, sessionmaker

from app.db.engine import engine

# После commit объекты остаются читаемыми и уходят в ответ API.
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_session() -> Generator[Session, None, None]:
    """Открывает сессию на время запроса и закрывает её в конце.

    Если сервис выбросил ошибку до своего commit, незавершённая транзакция откатывается.
    """
    session = SessionLocal()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
