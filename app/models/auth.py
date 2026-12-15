import re
from typing import Annotated

from pydantic import AfterValidator, BaseModel, Field

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 256
PASSWORD_SPECIAL_CHARACTERS = "^:;,.!~`"
LOGIN_MAX_LENGTH = 256

_LOWERCASE_LATIN = re.compile(r"[a-z]")
_UPPERCASE_LATIN = re.compile(r"[A-Z]")
_DIGIT = re.compile(r"\d")
_SPECIAL = re.compile("[" + re.escape(PASSWORD_SPECIAL_CHARACTERS) + "]")


def validate_password(password: str) -> str:
    if (
        len(password) < PASSWORD_MIN_LENGTH
        or len(password) > PASSWORD_MAX_LENGTH
        or _LOWERCASE_LATIN.search(password) is None
        or _UPPERCASE_LATIN.search(password) is None
        or _DIGIT.search(password) is None
        or _SPECIAL.search(password) is None
    ):
        raise ValueError(
            "Пароль должен быть длиной от 8 до 256 символов и содержать "
            "строчную и заглавную латинские буквы, цифру и спецсимвол "
            f"из набора {PASSWORD_SPECIAL_CHARACTERS}"
        )
    return password


Password = Annotated[str, AfterValidator(validate_password)]


class LoginRequest(BaseModel):
    login: str = Field(min_length=1, max_length=LOGIN_MAX_LENGTH)
    password: str = Field(min_length=1, max_length=PASSWORD_MAX_LENGTH)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=PASSWORD_MAX_LENGTH)
    new_password: Password
