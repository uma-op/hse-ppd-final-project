from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import MetaData


class Base(DeclarativeBase):
    """Общий базовый класс таблиц. Все они лежат в схеме public."""

    metadata = MetaData(schema="public")
