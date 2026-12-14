from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import BankAccount, Transaction


class AccountNotFoundError(Exception):
    """Raised when the customer does not own the requested account."""


class AccountInactiveError(Exception):
    """Raised when a transaction targets an inactive account."""


class InsufficientFundsError(Exception):
    """Raised when a withdrawal exceeds the available balance."""


def _get_active_account_for_update(
    db: Session,
    *,
    account_id: int,
    customer_id: int,
) -> BankAccount:
    account = db.scalar(
        select(BankAccount)
        .where(
            BankAccount.id == account_id,
            BankAccount.customer_id == customer_id,
        )
        .with_for_update()
    )

    if account is None:
        raise AccountNotFoundError(account_id)

    if account.status != "active":
        raise AccountInactiveError(account_id)

    return account


def deposit(
    db: Session,
    *,
    account_id: int,
    customer_id: int,
    amount: Decimal,
    description: str | None = None,
) -> Transaction:
    account = _get_active_account_for_update(
        db,
        account_id=account_id,
        customer_id=customer_id,
    )

    account.balance += amount
    ledger_entry = Transaction(
        account_id=account.id,
        transaction_type="deposit",
        amount=amount,
        balance_after=account.balance,
        description=description,
    )

    try:
        db.add(ledger_entry)
        db.commit()
        db.refresh(ledger_entry)
    except Exception:
        db.rollback()
        raise

    return ledger_entry


def withdraw(
    db: Session,
    *,
    account_id: int,
    customer_id: int,
    amount: Decimal,
    description: str | None = None,
) -> Transaction:
    account = _get_active_account_for_update(
        db,
        account_id=account_id,
        customer_id=customer_id,
    )

    if account.balance < amount:
        raise InsufficientFundsError(account_id)

    account.balance -= amount
    ledger_entry = Transaction(
        account_id=account.id,
        transaction_type="withdrawal",
        amount=amount,
        balance_after=account.balance,
        description=description,
    )

    try:
        db.add(ledger_entry)
        db.commit()
        db.refresh(ledger_entry)
    except Exception:
        db.rollback()
        raise

    return ledger_entry