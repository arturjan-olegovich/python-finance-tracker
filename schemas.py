from decimal import Decimal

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

Name255 = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255)
]

Money = Annotated[
    Decimal,
    Field(max_digits=14, decimal_places=2)
]


class AccountData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Name255
    account_type_id: int = Field(gt=0)
    currency_id: int = Field(gt=0)
    initial_balance: Money = Decimal("0.00")


class AccountResponse(AccountData):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int


class TypeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class AccountTypeResponse(TypeResponse):
    description: str | None


class CurrencyResponse(TypeResponse):
    code: str
    symbol: str


class CategoryData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Name255
    category_type_id: int = Field(gt=0)
    parent_category_id: int | None = Field(default=None, gt=0)


class CategoryResponse(CategoryData):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int


class TagData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Name


class TagResponse(TagData):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int


class AccountTypeData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Name
    description: str | None = Field(default=None, max_length=2000)


class CurrencyData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = Field(pattern=r"^[A-Z]{3}$")
    name: Name
    symbol: str = Field(min_length=1, max_length=10)
