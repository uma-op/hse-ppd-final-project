import hashlib
import hmac
import secrets

_ALGORITHM = "pbkdf2_sha256"
_ITERATIONS = 100_000


def hash_password(password: str) -> str:
    """Возвращает хеш в формате алгоритм$итерации$соль$hex."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), _ITERATIONS
    )
    return f"{_ALGORITHM}${_ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, password_hash: str) -> bool:
    """Сверяет пароль с сохранённым хешем.

    Сравнение идёт через compare_digest, чтобы время ответа не выдавало,
    на каком символе хеши разошлись. Битый формат хеша считается несовпадением.
    """
    try:
        algorithm, iterations, salt, digest = password_hash.split("$")
        if algorithm != _ALGORITHM:
            return False
        check = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt.encode(), int(iterations)
        ).hex()
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(check, digest)
