from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies.authentication import get_current_customer
from ..models import BankAccount, Customer
from ..schemas import AccountCreate, AccountRead
from ..services.accounts import create_savings_account


router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.get("", response_model=list[AccountRead])
def list_accounts(
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
) -> list[BankAccount]:
    accounts = db.scalars(
        select(BankAccount)
        .where(BankAccount.customer_id == current_customer.id)
        .order_by(BankAccount.created_at.desc(), BankAccount.id.desc())
    ).all()
    return list(accounts)


@router.post(
    "",
    response_model=AccountRead,
    status_code=status.HTTP_201_CREATED,
)
def open_account(
    account_data: AccountCreate,
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
) -> AccountRead:
    return create_savings_account(
        db,
        customer_id=current_customer.id,
        currency=account_data.currency,
    )
