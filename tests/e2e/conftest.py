import os
import socket
from pathlib import Path

from dotenv import dotenv_values

_env_file = dotenv_values(Path(__file__).resolve().parents[2] / ".env")


def _use_localhost_if_unresolved(name: str) -> None:
    host = os.environ.get(name, _env_file.get(name))
    if not host:
        return
    try:
        socket.getaddrinfo(host, None)
    except socket.gaierror:
        # Compose hostnames such as `db` and `redis` are not visible from the host.
        os.environ[name] = "localhost"


_use_localhost_if_unresolved("DB_HOST")
_use_localhost_if_unresolved("REDIS_HOST")

import pytest
from fastapi.testclient import TestClient

from main import app
from tests.e2e.client import login


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def user_token(client: TestClient) -> str:
    return login(client, "user", "user")


@pytest.fixture
def admin_token(client: TestClient) -> str:
    return login(client, "admin", "admin")
