from sqlalchemy import create_engine
from app.config import database_url

engine = create_engine(database_url(), echo=True)

# Импорт регистрирует таблицы в metadata. Имена в этом модуле дальше не используются.
from app.schemas.items import Item
from app.schemas.orders import Order
from app.schemas.order_parts import OrderPart
from app.schemas.categories import Category
from app.schemas.feedbacks import Feedback
from app.schemas.users import User
from app.schemas.item_views import ItemView
