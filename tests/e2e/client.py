from fastapi.testclient import TestClient

PAGINATION = {"offset": 0, "limit": 10}


def auth_header(token: str) -> dict[str, str]:
    """Заголовок Authorization для переданного токена."""
    return {"Authorization": f"Bearer {token}"}


def login(client: TestClient, username: str, password: str) -> str:
    """Входит под учётной записью и возвращает токен."""
    response = client.post(
        "/api/v1/auth/login",
        json={"login": username, "password": password},
    )
    assert response.status_code == 200, response.text
    return response.json()["token"]


def catalog_item(client: TestClient, token: str) -> dict:
    """Находит начальный товар «Чай» в каталоге."""
    response = client.post(
        "/api/v1/items/get",
        headers=auth_header(token),
        json={"name": "Чай", "pagination": PAGINATION},
    )
    assert response.status_code == 200, response.text
    items = response.json()["items"]
    assert items, "seed item is missing"
    return items[0]


def discard_open_orders(client: TestClient, token: str) -> None:
    """Удаляет незакрытые заказы пользователя.

    Новая позиция попала бы в уже открытую корзину, и сумма заказа не сошлась бы.
    """
    while True:
        response = client.post(
            "/api/v1/orders/get",
            headers=auth_header(token),
            json={"placed": False, "pagination": PAGINATION},
        )
        assert response.status_code == 200, response.text
        orders = response.json()["orders"]
        if not orders:
            return
        for order in orders:
            deleted = client.delete(
                f"/api/v1/orders/delete/{order['id']}",
                headers=auth_header(token),
            )
            assert deleted.status_code == 204, deleted.text
