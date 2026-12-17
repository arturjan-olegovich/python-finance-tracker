from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints


Name = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]


class UserRegister(BaseModel):
    model_config = ConfigDict(extra="forbid")

    login: Name
    password: str = Field(min_length=8, max_length=128)
    last_name: Name
    first_name: Name
    middle_name: str | None = Field(default=None, max_length=100)


class UserLogin(BaseModel):
    login: Name
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    last_name: str
    first_name: str
    middle_name: str | None
    is_admin: bool
