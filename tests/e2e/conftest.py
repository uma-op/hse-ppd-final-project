import os
import socket
from pathlib import Path

from dotenv import dotenv_values

_env_file = dotenv_values(Path(__file__).resolve().parents[2] / ".env")
_db_host = os.environ.get("DB_HOST", _env_file.get("DB_HOST", "localhost"))
_db_port = int(os.environ.get("DB_PORT", _env_file.get("DB_PORT", "5432")))
try:
    socket.getaddrinfo(_db_host, _db_port)
except socket.gaierror:
    # .env points at the Compose hostname `db`, which is not visible from the host.
    os.environ["DB_HOST"] = "localhost"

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
