import pytest
from fastapi.testclient import TestClient

from tests.e2e.client import (
    PAGINATION,
    auth_header,
    catalog_item,
    discard_open_orders,
    login,
)


def test_login_rejects_wrong_password(client: TestClient):
    """Неверный пароль не выдаёт токен."""
    response = client.post(
        "/api/v1/auth/login",
        json={"login": "user", "password": "wrong"},
    )
    assert response.status_code == 401


def test_request_without_token_is_rejected(client: TestClient):
    """Запрос без токена отклоняется."""
    response = client.post(
        "/api/v1/categories/get",
        json={"pagination": PAGINATION},
    )
    assert response.status_code == 401


def test_regular_user_cannot_list_users(
    client: TestClient, user_token: str, admin_token: str
):
    """Список пользователей закрыт для обычного пользователя и открыт администратору."""
    denied = client.post(
        "/api/v1/users/get",
        headers=auth_header(user_token),
        json={"pagination": PAGINATION},
    )
    assert denied.status_code == 403

    allowed = client.post(
        "/api/v1/users/get",
        headers=auth_header(admin_token),
        json={"login": "user", "pagination": PAGINATION},
    )
    assert allowed.status_code == 200, allowed.text
    users = allowed.json()["users"]
    assert any(user["login"] == "user" and user["is_admin"] is False for user in users)


def test_viewing_item_is_recorded(client: TestClient, user_token: str):
    """Открытие карточки товара попадает в историю просмотров."""
    item = catalog_item(client, user_token)

    viewed = client.get(
        f"/api/v1/items/get/{item['id']}",
        headers=auth_header(user_token),
    )
    assert viewed.status_code == 200, viewed.text

    history = client.post(
        "/api/v1/item-views/get",
        headers=auth_header(user_token),
        json={"pagination": PAGINATION},
    )
    assert history.status_code == 200, history.text
    views = history.json()["item_views"]
    assert views
    assert views[0]["item_id"] == item["id"]


def test_user_places_order(client: TestClient, user_token: str):
    """Пользователь собирает корзину, оформляет её и больше не меняет состав."""
    discard_open_orders(client, user_token)
    item = catalog_item(client, user_token)
    price = item["price"]

    created = client.post(
        "/api/v1/order-parts/create",
        headers=auth_header(user_token),
        json={"item_id": item["id"], "quantity": 2},
    )
    assert created.status_code == 201, created.text
    created_body = created.json()
    order = created_body["order"]
    part = created_body["order_part"]
    assert order["placement_timestamp"] is None
    assert order["total_price"] == pytest.approx(price * 2)
    assert part["quantity"] == 2

    updated = client.post(
        f"/api/v1/order-parts/update/{part['id']}",
        headers=auth_header(user_token),
        json={"quantity": 3},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["quantity"] == 3

    placed = client.post(
        f"/api/v1/orders/place/{order['id']}",
        headers=auth_header(user_token),
    )
    assert placed.status_code == 200, placed.text
    placed_body = placed.json()
    assert placed_body["placement_timestamp"] is not None
    assert placed_body["total_price"] == pytest.approx(price * 3)

    details = client.get(
        f"/api/v1/orders/get/{order['id']}",
        headers=auth_header(user_token),
    )
    assert details.status_code == 200, details.text
    details_body = details.json()
    assert details_body["placement_timestamp"] == placed_body["placement_timestamp"]
    assert details_body["total_price"] == pytest.approx(price * 3)
    assert details_body["order_parts"][0]["quantity"] == 3

    rejected = client.post(
        f"/api/v1/order-parts/update/{part['id']}",
        headers=auth_header(user_token),
        json={"quantity": 1},
    )
    assert rejected.status_code == 409


def test_feedback_on_placed_order_updates_rating(client: TestClient, user_token: str):
    """Отзыв на оформленную позицию заполняет рейтинг товара."""
    discard_open_orders(client, user_token)
    item = catalog_item(client, user_token)

    created = client.post(
        "/api/v1/order-parts/create",
        headers=auth_header(user_token),
        json={"item_id": item["id"], "quantity": 1},
    )
    assert created.status_code == 201, created.text
    order_id = created.json()["order"]["id"]
    part_id = created.json()["order_part"]["id"]

    placed = client.post(
        f"/api/v1/orders/place/{order_id}",
        headers=auth_header(user_token),
    )
    assert placed.status_code == 200, placed.text

    feedback = client.post(
        "/api/v1/feedbacks/create",
        headers=auth_header(user_token),
        json={
            "order_part_id": part_id,
            "content": "Хороший чай",
            "rating": 5,
        },
    )
    assert feedback.status_code == 201, feedback.text
    assert feedback.json()["rating"] == 5

    updated_item = client.get(
        f"/api/v1/items/get/{item['id']}",
        headers=auth_header(user_token),
    )
    assert updated_item.status_code == 200, updated_item.text
    rating = updated_item.json()["rating"]
    assert rating is not None
    assert 1 <= rating <= 5


def test_refresh_replaces_token(client: TestClient):
    """Обновление выдаёт новый токен, а старый перестаёт действовать."""
    old_token = login(client, "user", "user")
    refreshed = client.post(
        "/api/v1/auth/refresh",
        headers=auth_header(old_token),
    )
    assert refreshed.status_code == 200, refreshed.text
    new_token = refreshed.json()["token"]
    assert new_token != old_token

    stale = client.post(
        "/api/v1/categories/get",
        headers=auth_header(old_token),
        json={"pagination": PAGINATION},
    )
    assert stale.status_code == 401

    fresh = client.post(
        "/api/v1/categories/get",
        headers=auth_header(new_token),
        json={"pagination": PAGINATION},
    )
    assert fresh.status_code == 200, fresh.text
