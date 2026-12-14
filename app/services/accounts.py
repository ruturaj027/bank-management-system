from decimal import Decimal
from secrets import randbelow

from sqlalchemy.orm import Session

from ..models import BankAccount, Customer


class CustomerNotFoundError(Exception):
    """Raised when the requested customer does not exist."""


class CustomerInactiveError(Exception):
    """Raised when an inactive customer tries to open an account."""


def create_savings_account(
    db: Session,
    *,
    customer_id: int,
    currency: str = "INR",
) -> BankAccount:
    customer = db.get(Customer, customer_id)

    if customer is None:
        raise CustomerNotFoundError(customer_id)

    if not customer.is_active:
        raise CustomerInactiveError(customer_id)

    account = BankAccount(
        account_number=f"{randbelow(10**14):014d}",
        customer_id=customer.id,
        account_type="savings",
        balance=Decimal("0.00"),
        status="active",
        currency=currency,
    )

    try:
        db.add(account)
        db.commit()
        db.refresh(account)
    except Exception:
        db.rollback()
        raise

    return account