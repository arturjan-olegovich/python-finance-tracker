from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    Numeric, Date, DateTime, CHAR, ForeignKey,
    UniqueConstraint, CheckConstraint, Index, text
)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    login = Column(String(100), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    last_name = Column(String(100), nullable=False)
    first_name = Column(String(100), nullable=False)
    middle_name = Column(String(100))
    is_admin = Column(Boolean, nullable=False, server_default=text("0"))


class AccountType(Base):
    __tablename__ = "account_types"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)


class Currency(Base):
    __tablename__ = "currencies"

    id = Column(Integer, primary_key=True)
    code = Column(CHAR(3), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    symbol = Column(String(10), nullable=False)


class CategoryType(Base):
    __tablename__ = "category_types"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)


class TransactionType(Base):
    __tablename__ = "transaction_types"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True)
    account_type_id = Column(Integer, ForeignKey("account_types.id"), nullable=False)
    currency_id = Column(Integer, ForeignKey("currencies.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)

    initial_balance = Column(
        Numeric(14, 2),
        nullable=False,
        server_default=text("0")
    )

    account_type = relationship("AccountType")
    currency = relationship("Currency")
    user = relationship("User")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    category_type_id = Column(Integer, ForeignKey("category_types.id"), nullable=False)
    parent_category_id = Column(Integer, ForeignKey("categories.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)

    category_type = relationship("CategoryType")
    parent = relationship("Category", remote_side=[id])
    user = relationship("User")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)

    user = relationship("User")

    __table_args__ = (
        UniqueConstraint("user_id", "name"),
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    to_account_id = Column(Integer, ForeignKey("accounts.id"))
    category_id = Column(Integer, ForeignKey("categories.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    transaction_type_id = Column(
        Integer,
        ForeignKey("transaction_types.id"),
        nullable=False
    )
    date = Column(DateTime, nullable=False)
    amount = Column(Numeric(14, 2), nullable=False)
    comment = Column(Text)

    account = relationship("Account", foreign_keys=[account_id])
    to_account = relationship("Account", foreign_keys=[to_account_id])

    category = relationship("Category")
    user = relationship("User")
    transaction_type = relationship("TransactionType")

    tags = relationship("Tag", secondary="transaction_tags")

    __table_args__ = (
        CheckConstraint("amount > 0"),
        CheckConstraint(
            "to_account_id IS NULL OR account_id <> to_account_id"
        ),
        Index("idx_transactions_user_date", "user_id", "date"),
    )


class TransactionTag(Base):
    __tablename__ = "transaction_tags"

    transaction_id = Column(
        Integer,
        ForeignKey("transactions.id", ondelete="CASCADE"),
        primary_key=True
    )

    tag_id = Column(
        Integer,
        ForeignKey("tags.id", ondelete="CASCADE"),
        primary_key=True
    )


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    currency_id = Column(Integer, ForeignKey("currencies.id"), nullable=False)
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    amount_limit = Column(Numeric(14, 2), nullable=False)

    category = relationship("Category")
    user = relationship("User")
    currency = relationship("Currency")

    __table_args__ = (
        CheckConstraint("amount_limit > 0"),
        CheckConstraint("period_start <= period_end"),
        UniqueConstraint(
            "user_id", "category_id", "currency_id", "period_start"
        ),
    )
