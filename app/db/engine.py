from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg://umaop:umaop@localhost:5432/internet_shop", echo=True
)
