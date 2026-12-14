from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..authentication.passwords import hash_password
from ..models import Customer, Role


class CustomerAlreadyExistsError(Exception):
    """Raised when a customer email is already registered."""


class CustomerRoleMissingError(Exception):
    """Raised when the customer role has not been added to the database."""


def register_customer(
    db: Session,
    *,
    full_name: str,
    email: str,
    phone: str | None,
    password: str,
) -> Customer:
    normalized_email = email.strip().lower()

    existing_customer = db.scalar(
        select(Customer).where(Customer.email == normalized_email)
    )
    if existing_customer:
        raise CustomerAlreadyExistsError(normalized_email)

    customer_role = db.scalar(
        select(Role).where(Role.name == "customer")
    )
    if customer_role is None:
        raise CustomerRoleMissingError(
            "Add the customer role to the roles table before registering."
        )

    customer = Customer(
        customer_number=f"CUST-{uuid4().hex[:12].upper()}",
        full_name=full_name.strip(),
        email=normalized_email,
        phone=phone,
        hashed_password=hash_password(password),
        role_id=customer_role.id,
    )

    try:
        db.add(customer)
        db.commit()
        db.refresh(customer)
    except Exception:
        db.rollback()
        raise

    return customer