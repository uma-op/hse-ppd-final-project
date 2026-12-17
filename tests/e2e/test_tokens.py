import time

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.redis_client import redis_client
from app.services.auth import TokenStore
from app.services.exceptions import UnauthorizedError


def test_login_stores_expiring_token(client: TestClient, user_token: str):
    """Вход кладёт токен в Redis со сроком жизни из настроек."""
    ttl = redis_client.ttl(f"auth:token:{user_token}")
    assert 0 < ttl <= settings.token_ttl_seconds


def test_expired_token_is_rejected():
    """Протухший токен больше не находит пользователя."""
    store = TokenStore(redis_client, ttl_seconds=60)
    user_id = 9_000_001
    token = store.issue(user_id)
    token_key = f"auth:token:{token}"
    user_key = f"auth:user:{user_id}"
    try:
        assert store.user_id(token) == user_id
        # EX у Redis считается в секундах, поэтому срок укорачивается через pexpire.
        redis_client.pexpire(token_key, 100)
        redis_client.pexpire(user_key, 100)
        time.sleep(0.2)
        with pytest.raises(UnauthorizedError):
            store.user_id(token)
    finally:
        redis_client.delete(token_key, user_key)
