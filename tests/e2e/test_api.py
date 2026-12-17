from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from tests.e2e.client import PAGINATION, auth_header, catalog_item, discard_open_orders

STRONG_PASSWORD = "Secret1!"
NEW_PASSWORD = "NewSecret1!"


def _suffix() -> str:
    return uuid4().hex[:8]


def _page(extra: dict | None = None, limit: int = 10) -> dict:
    body = {"pagination": {"offset": 0, "limit": limit}}
    if extra:
        body.update(extra)
    return body


def _create_user(
    client: TestClient, admin_token: str, *, login: str, password: str = STRONG_PASSWORD
) -> dict:
    response = client.post(
        "/api/v1/users/create",
        headers=auth_header(admin_token),
        json={
            "first_name": "Тест",
            "last_name": "Тестов",
            "login": login,
            "password": password,
            "is_admin": False,
            "email": f"{login}@example.com",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def _delete_user(client: TestClient, admin_token: str, user_id: int) -> None:
    response = client.delete(
        f"/api/v1/users/delete/{user_id}",
        headers=auth_header(admin_token),
    )
    assert response.status_code == 204, response.text


def test_change_password_replaces_only_the_new_secret(
    client: TestClient, admin_token: str
):
    """Смена пароля принимает новый секрет и отвергает старый и слабый."""
    login_name = f"pwd{_suffix()}"
    created = _create_user(client, admin_token, login=login_name)
    token = client.post(
        "/api/v1/auth/login",
        json={"login": login_name, "password": STRONG_PASSWORD},
    )
    assert token.status_code == 200, token.text
    token = token.json()["token"]

    wrong_current = client.post(
        "/api/v1/auth/change-password",
        headers=auth_header(token),
        json={"current_password": "wrong", "new_password": NEW_PASSWORD},
    )
    assert wrong_current.status_code == 401

    weak = client.post(
        "/api/v1/auth/change-password",
        headers=auth_header(token),
        json={"current_password": STRONG_PASSWORD, "new_password": "short"},
    )
    assert weak.status_code == 422

    changed = client.post(
        "/api/v1/auth/change-password",
        headers=auth_header(token),
        json={"current_password": STRONG_PASSWORD, "new_password": NEW_PASSWORD},
    )
    assert changed.status_code == 204

    old_login = client.post(
        "/api/v1/auth/login",
        json={"login": login_name, "password": STRONG_PASSWORD},
    )
    assert old_login.status_code == 401
    new_login = client.post(
        "/api/v1/auth/login",
        json={"login": login_name, "password": NEW_PASSWORD},
    )
    assert new_login.status_code == 200, new_login.text
    _delete_user(client, admin_token, created["id"])


def test_user_catalog_lifecycle(client: TestClient, admin_token: str, user_token: str):
    """Администратор создаёт, фильтрует, меняет и удаляет категорию и товар."""
    marker = _suffix()
    denied = client.post(
        "/api/v1/categories/create",
        headers=auth_header(user_token),
        json={"name": f"Запрет{marker}"},
    )
    assert denied.status_code == 403

    created_category = client.post(
        "/api/v1/categories/create",
        headers=auth_header(admin_token),
        json={"name": f"Кат{marker}"},
    )
    assert created_category.status_code == 201, created_category.text
    category = created_category.json()
    category_id = category["id"]
    item_id = None
    try:
        missing_category = client.post(
            "/api/v1/items/create",
            headers=auth_header(admin_token),
            json={"name": "Без категории", "price": 10, "category_id": 999999999},
        )
        assert missing_category.status_code == 404

        forbidden_item = client.post(
            "/api/v1/items/create",
            headers=auth_header(user_token),
            json={"name": f"Товар{marker}", "price": 10, "category_id": category_id},
        )
        assert forbidden_item.status_code == 403

        invalid_price = client.post(
            "/api/v1/items/create",
            headers=auth_header(admin_token),
            json={"name": f"Товар{marker}", "price": 0, "category_id": category_id},
        )
        assert invalid_price.status_code == 422

        created_item = client.post(
            "/api/v1/items/create",
            headers=auth_header(admin_token),
            json={
                "name": f"Товар{marker}",
                "price": 3210,
                "category_id": category_id,
            },
        )
        assert created_item.status_code == 201, created_item.text
        item = created_item.json()
        item_id = item["id"]
        assert item["rating"] is None
        assert "password" not in item

        fetched_category = client.get(
            f"/api/v1/categories/get/{category_id}",
            headers=auth_header(user_token),
        )
        assert fetched_category.status_code == 200, fetched_category.text
        assert fetched_category.json()["name"] == f"Кат{marker}"

        categories = client.post(
            "/api/v1/categories/get",
            headers=auth_header(user_token),
            json=_page({"name": marker}),
        )
        assert categories.status_code == 200, categories.text
        assert any(row["id"] == category_id for row in categories.json()["categories"])

        by_name = client.post(
            "/api/v1/items/get",
            headers=auth_header(user_token),
            json=_page({"name": marker, "category": category_id}),
        )
        assert by_name.status_code == 200, by_name.text
        assert [row["id"] for row in by_name.json()["items"]] == [item_id]

        by_price = client.post(
            "/api/v1/items/get",
            headers=auth_header(user_token),
            json=_page({"price": {"lower_bound": 3210, "upper_bound": 3210}}),
        )
        assert by_price.status_code == 200, by_price.text
        assert any(row["id"] == item_id for row in by_price.json()["items"])

        by_rating = client.post(
            "/api/v1/items/get",
            headers=auth_header(user_token),
            json=_page({"name": marker, "rating": 1}),
        )
        assert by_rating.status_code == 200, by_rating.text
        assert by_rating.json()["items"] == []

        renamed = client.post(
            f"/api/v1/categories/update/{category_id}",
            headers=auth_header(admin_token),
            json={"name": f"Нов{marker}"},
        )
        assert renamed.status_code == 200, renamed.text
        assert renamed.json()["name"] == f"Нов{marker}"

        updated_item = client.post(
            f"/api/v1/items/update/{item_id}",
            headers=auth_header(admin_token),
            json={"price": 3220},
        )
        assert updated_item.status_code == 200, updated_item.text
        assert updated_item.json()["price"] == pytest.approx(3220)
        assert updated_item.json()["name"] == f"Товар{marker}"

        blocked_category = client.delete(
            f"/api/v1/categories/delete/{category_id}",
            headers=auth_header(admin_token),
        )
        assert blocked_category.status_code == 409

        deleted_item = client.delete(
            f"/api/v1/items/delete/{item_id}",
            headers=auth_header(admin_token),
        )
        assert deleted_item.status_code == 204
        item_id = None
        missing_item = client.get(
            f"/api/v1/items/get/{created_item.json()['id']}",
            headers=auth_header(user_token),
        )
        assert missing_item.status_code == 404

        deleted_category = client.delete(
            f"/api/v1/categories/delete/{category_id}",
            headers=auth_header(admin_token),
        )
        assert deleted_category.status_code == 204
        category_id = None
        missing_category_get = client.get(
            f"/api/v1/categories/get/{category['id']}",
            headers=auth_header(user_token),
        )
        assert missing_category_get.status_code == 404
    finally:
        if item_id is not None:
            client.delete(
                f"/api/v1/items/delete/{item_id}",
                headers=auth_header(admin_token),
            )
        if category_id is not None:
            client.delete(
                f"/api/v1/categories/delete/{category_id}",
                headers=auth_header(admin_token),
            )


def test_pagination_rejects_a_single_row_page(client: TestClient, user_token: str):
    """Размер страницы 1 не проходит валидацию."""
    response = client.post(
        "/api/v1/categories/get",
        headers=auth_header(user_token),
        json=_page(limit=1),
    )
    assert response.status_code == 422


def test_cart_can_be_read_and_emptied(client: TestClient, user_token: str):
    """Позицию корзины можно прочитать и удалить, пока заказ не оформлен."""
    discard_open_orders(client, user_token)
    item = catalog_item(client, user_token)
    invalid_quantity = client.post(
        "/api/v1/order-parts/create",
        headers=auth_header(user_token),
        json={"item_id": item["id"], "quantity": 0},
    )
    assert invalid_quantity.status_code == 422

    created = client.post(
        "/api/v1/order-parts/create",
        headers=auth_header(user_token),
        json={"item_id": item["id"], "quantity": 2},
    )
    assert created.status_code == 201, created.text
    order_id = created.json()["order"]["id"]
    part_id = created.json()["order_part"]["id"]

    fetched = client.get(
        f"/api/v1/order-parts/get/{part_id}",
        headers=auth_header(user_token),
    )
    assert fetched.status_code == 200, fetched.text
    assert fetched.json()["quantity"] == 2

    listed = client.post(
        "/api/v1/order-parts/get",
        headers=auth_header(user_token),
        json=_page({"order_id": order_id}),
    )
    assert listed.status_code == 200, listed.text
    assert [row["id"] for row in listed.json()["order_parts"]] == [part_id]

    carts = client.post(
        "/api/v1/orders/get",
        headers=auth_header(user_token),
        json=_page({"placed": False}),
    )
    assert carts.status_code == 200, carts.text
    assert any(row["id"] == order_id for row in carts.json()["orders"])

    deleted_part = client.delete(
        f"/api/v1/order-parts/delete/{part_id}",
        headers=auth_header(user_token),
    )
    assert deleted_part.status_code == 204
    missing_part = client.get(
        f"/api/v1/order-parts/get/{part_id}",
        headers=auth_header(user_token),
    )
    assert missing_part.status_code == 404

    order = client.get(
        f"/api/v1/orders/get/{order_id}",
        headers=auth_header(user_token),
    )
    assert order.status_code == 200, order.text
    assert order.json()["total_price"] == pytest.approx(0)
    assert order.json()["order_parts"] == []

    deleted_order = client.delete(
        f"/api/v1/orders/delete/{order_id}",
        headers=auth_header(user_token),
    )
    assert deleted_order.status_code == 204
    missing_order = client.get(
        f"/api/v1/orders/get/{order_id}",
        headers=auth_header(user_token),
    )
    assert missing_order.status_code == 404


def test_placed_order_cannot_be_deleted(client: TestClient, user_token: str):
    """Оформленный заказ остаётся в списке оформленных и не удаляется."""
    discard_open_orders(client, user_token)
    item = catalog_item(client, user_token)
    created = client.post(
        "/api/v1/order-parts/create",
        headers=auth_header(user_token),
        json={"item_id": item["id"], "quantity": 1},
    )
    assert created.status_code == 201, created.text
    order_id = created.json()["order"]["id"]
    placed = client.post(
        f"/api/v1/orders/place/{order_id}",
        headers=auth_header(user_token),
    )
    assert placed.status_code == 200, placed.text

    deleted = client.delete(
        f"/api/v1/orders/delete/{order_id}",
        headers=auth_header(user_token),
    )
    assert deleted.status_code == 409

    found = False
    offset = 0
    while True:
        page = client.post(
            "/api/v1/orders/get",
            headers=auth_header(user_token),
            json={"placed": True, "pagination": {"offset": offset, "limit": 100}},
        )
        assert page.status_code == 200, page.text
        orders = page.json()["orders"]
        if any(row["id"] == order_id for row in orders):
            found = True
            break
        if len(orders) < 100:
            break
        offset += 100
    assert found


def test_feedback_is_readable_and_removed_by_its_author(
    client: TestClient, user_token: str
):
    """Отзыв читается по id и списком, автор может его удалить."""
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

    too_early = client.post(
        "/api/v1/feedbacks/create",
        headers=auth_header(user_token),
        json={"order_part_id": part_id, "content": "Рано", "rating": 4},
    )
    assert too_early.status_code == 409

    invalid_rating = client.post(
        "/api/v1/feedbacks/create",
        headers=auth_header(user_token),
        json={"order_part_id": part_id, "content": "Оценка", "rating": 6},
    )
    assert invalid_rating.status_code == 422

    placed = client.post(
        f"/api/v1/orders/place/{order_id}",
        headers=auth_header(user_token),
    )
    assert placed.status_code == 200, placed.text
    created_feedback = client.post(
        "/api/v1/feedbacks/create",
        headers=auth_header(user_token),
        json={"order_part_id": part_id, "content": "Хороший чай", "rating": 4},
    )
    assert created_feedback.status_code == 201, created_feedback.text
    feedback_id = created_feedback.json()["id"]

    fetched = client.get(
        f"/api/v1/feedbacks/get/{feedback_id}",
        headers=auth_header(user_token),
    )
    assert fetched.status_code == 200, fetched.text
    assert fetched.json()["content"] == "Хороший чай"

    listed = client.post(
        "/api/v1/feedbacks/get",
        headers=auth_header(user_token),
        json=_page({"order_part_id": part_id}),
    )
    assert listed.status_code == 200, listed.text
    assert any(row["id"] == feedback_id for row in listed.json()["feedbacks"])

    deleted = client.delete(
        f"/api/v1/feedbacks/delete/{feedback_id}",
        headers=auth_header(user_token),
    )
    assert deleted.status_code == 204
    missing = client.get(
        f"/api/v1/feedbacks/get/{feedback_id}",
        headers=auth_header(user_token),
    )
    assert missing.status_code == 404


def test_user_cannot_delete_someone_elses_feedback(
    client: TestClient, admin_token: str, user_token: str
):
    """Чужой отзыв удалить нельзя."""
    login_name = f"buyer{_suffix()}"
    buyer = _create_user(client, admin_token, login=login_name)
    buyer_token = client.post(
        "/api/v1/auth/login",
        json={"login": login_name, "password": STRONG_PASSWORD},
    )
    assert buyer_token.status_code == 200, buyer_token.text
    buyer_token = buyer_token.json()["token"]
    item = catalog_item(client, buyer_token)
    created = client.post(
        "/api/v1/order-parts/create",
        headers=auth_header(buyer_token),
        json={"item_id": item["id"], "quantity": 1},
    )
    assert created.status_code == 201, created.text
    order_id = created.json()["order"]["id"]
    part_id = created.json()["order_part"]["id"]
    placed = client.post(
        f"/api/v1/orders/place/{order_id}",
        headers=auth_header(buyer_token),
    )
    assert placed.status_code == 200, placed.text
    feedback = client.post(
        "/api/v1/feedbacks/create",
        headers=auth_header(buyer_token),
        json={"order_part_id": part_id, "content": "Мой отзыв", "rating": 5},
    )
    assert feedback.status_code == 201, feedback.text
    feedback_id = feedback.json()["id"]

    foreign = client.delete(
        f"/api/v1/feedbacks/delete/{feedback_id}",
        headers=auth_header(user_token),
    )
    assert foreign.status_code == 403
    hidden_part = client.get(
        f"/api/v1/order-parts/get/{part_id}",
        headers=auth_header(user_token),
    )
    assert hidden_part.status_code == 404

    own = client.delete(
        f"/api/v1/feedbacks/delete/{feedback_id}",
        headers=auth_header(buyer_token),
    )
    assert own.status_code == 204, own.text
    assert buyer["id"] > 0


def test_admin_manages_user_accounts(
    client: TestClient, admin_token: str, user_token: str
):
    """Администратор создаёт, читает, меняет и удаляет пользователя."""
    login_name = f"acc{_suffix()}"
    duplicate = client.post(
        "/api/v1/users/create",
        headers=auth_header(user_token),
        json={
            "first_name": "Нет",
            "last_name": "Прав",
            "login": login_name,
            "password": STRONG_PASSWORD,
            "is_admin": False,
        },
    )
    assert duplicate.status_code == 403

    weak = client.post(
        "/api/v1/users/create",
        headers=auth_header(admin_token),
        json={
            "first_name": "Тест",
            "last_name": "Тестов",
            "login": login_name,
            "password": "user",
            "is_admin": False,
        },
    )
    assert weak.status_code == 422

    created = _create_user(client, admin_token, login=login_name)
    assert created["login"] == login_name
    assert "password" not in created

    fetched = client.get(
        f"/api/v1/users/get/{created['id']}",
        headers=auth_header(admin_token),
    )
    assert fetched.status_code == 200, fetched.text
    assert fetched.json()["email"] == f"{login_name}@example.com"

    found = client.post(
        "/api/v1/users/get",
        headers=auth_header(admin_token),
        json=_page({"login": login_name}),
    )
    assert found.status_code == 200, found.text
    assert [row["id"] for row in found.json()["users"]] == [created["id"]]

    updated = client.post(
        f"/api/v1/users/update/{created['id']}",
        headers=auth_header(admin_token),
        json={"first_name": "Обновлён"},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["first_name"] == "Обновлён"
    assert updated.json()["login"] == login_name

    conflict = client.post(
        "/api/v1/users/create",
        headers=auth_header(admin_token),
        json={
            "first_name": "Тест",
            "last_name": "Тестов",
            "login": login_name,
            "password": STRONG_PASSWORD,
            "is_admin": False,
        },
    )
    assert conflict.status_code == 409

    missing = client.get(
        "/api/v1/users/get/999999999",
        headers=auth_header(admin_token),
    )
    assert missing.status_code == 404
    _delete_user(client, admin_token, created["id"])
    gone = client.get(
        f"/api/v1/users/get/{created['id']}",
        headers=auth_header(admin_token),
    )
    assert gone.status_code == 404


def test_visitor_can_register_as_customer(client: TestClient, admin_token: str):
    """Регистрация создаёт покупателя и пускает его в каталог.

    Права администратора при этом не выдаются.
    """
    login_name = f"reg{_suffix()}"
    weak = client.post(
        "/api/v1/auth/register",
        json={
            "first_name": "Рег",
            "last_name": "Истратор",
            "login": login_name,
            "password": "user",
        },
    )
    assert weak.status_code == 422

    taken = client.post(
        "/api/v1/auth/register",
        json={
            "first_name": "Рег",
            "last_name": "Истратор",
            "login": "user",
            "password": STRONG_PASSWORD,
        },
    )
    assert taken.status_code == 409

    created = client.post(
        "/api/v1/auth/register",
        json={
            "first_name": "Рег",
            "last_name": "Истратор",
            "login": login_name,
            "password": STRONG_PASSWORD,
            "email": f"{login_name}@example.com",
            "is_admin": True,
        },
    )
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["login"] == login_name
    assert body["is_admin"] is False
    assert "password" not in body
    try:
        logged_in = client.post(
            "/api/v1/auth/login",
            json={"login": login_name, "password": STRONG_PASSWORD},
        )
        assert logged_in.status_code == 200, logged_in.text
        catalog = client.post(
            "/api/v1/categories/get",
            headers=auth_header(logged_in.json()["token"]),
            json=_page(),
        )
        assert catalog.status_code == 200, catalog.text
        users = client.post(
            "/api/v1/users/get",
            headers=auth_header(logged_in.json()["token"]),
            json=_page(),
        )
        assert users.status_code == 403
    finally:
        _delete_user(client, admin_token, body["id"])
