from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    SecretStr,
    EmailStr
)


class LoginRequest(BaseModel):

    username: str = Field(
        min_length=3,
        max_length=100
    )

    password: SecretStr = Field(
        min_length=1,
        max_length=128
    )


class UserResponse(BaseModel):

    id: int
    username: str
    full_name: str
    email: EmailStr
    roles: list[str]
    permissions: list[str]


class LoginResponse(BaseModel):

    access_token: str

    token_type: Literal["bearer"] = "bearer"

    expires_in: int

    user: UserResponse


class RefreshResponse(BaseModel):

    access_token: str

    token_type: Literal["bearer"] = "bearer"

    expires_in: int


class LogoutResponse(BaseModel):

    message: str