"""Seed category, item, user and admin

Revision ID: b7e4c2a91f08
Revises: 95d0908ea035
Create Date: 2026-12-16 13:44:00.000000

user / user
admin / admin

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "b7e4c2a91f08"
down_revision: Union[str, Sequence[str], None] = "95d0908ea035"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

USER_PASSWORD_HASH = (
    "pbkdf2_sha256$100000$0c26d70edfc4bd1c8ea8f514a86a616b$"
    "4d2f07d940d99cb20eb8babb11066a79c99f663819a1d80d1f2e710a952f2259"
)
ADMIN_PASSWORD_HASH = (
    "pbkdf2_sha256$100000$540bc202fa1c3ac54178b3b27bb2405b$"
    "6ee8ffc3ac4d43124b72807ec4e1725d34a75dd1d169bb5b25fa35a0652a596a"
)


def upgrade() -> None:
    """Insert the initial shop records."""
    connection = op.get_bind()
    connection.execute(
        sa.text("""
            INSERT INTO users (
                first_name, last_name, email, login, password_hash, is_admin
            )
            VALUES
                (
                    :user_first_name,
                    :user_last_name,
                    :user_email,
                    :user_login,
                    :user_password_hash,
                    false
                ),
                (
                    :admin_first_name,
                    :admin_last_name,
                    :admin_email,
                    :admin_login,
                    :admin_password_hash,
                    true
                )
            """),
        {
            "user_first_name": "Пользователь",
            "user_last_name": "Пользователев",
            "user_email": "user@example.com",
            "user_login": "user",
            "user_password_hash": USER_PASSWORD_HASH,
            "admin_first_name": "Админов",
            "admin_last_name": "Админ",
            "admin_email": "admin@example.com",
            "admin_login": "admin",
            "admin_password_hash": ADMIN_PASSWORD_HASH,
        },
    )
    category_id = connection.execute(
        sa.text("INSERT INTO categories (name) VALUES (:name) RETURNING id"),
        {"name": "Чай"},
    ).scalar_one()
    connection.execute(
        sa.text("""
            INSERT INTO items (name, price, rating, category_id)
            VALUES (:name, :price, NULL, :category_id)
            """),
        {"name": "Чай улун", "price": 490.0, "category_id": category_id},
    )


def downgrade() -> None:
    """Remove the initial shop records."""
    connection = op.get_bind()
    connection.execute(
        sa.text("DELETE FROM items WHERE name = :name"),
        {"name": "Чай улун"},
    )
    connection.execute(
        sa.text("DELETE FROM categories WHERE name = :name"),
        {"name": "Чай"},
    )
    connection.execute(
        sa.text("DELETE FROM users WHERE login = :user OR login = :admin"),
        {"user": "user", "admin": "admin"},
    )
