from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies.authentication import get_current_customer
from ..models import BankAccount, Customer, Transaction
from ..schemas import MoneyMovementCreate, TransactionRead
from ..services.transactions import (
    AccountInactiveError,
    AccountNotFoundError,
    InsufficientFundsError,
    deposit as make_deposit,
    withdraw as make_withdrawal,
)


router = APIRouter(prefix="/accounts", tags=["Transactions"])


@router.get(
    "/{account_id}/transactions",
    response_model=list[TransactionRead],
)
def list_transactions(
    account_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
) -> list[Transaction]:
    account_id_owned = db.scalar(
        select(BankAccount.id).where(
            BankAccount.id == account_id,
            BankAccount.customer_id == current_customer.id,
        )
    )
    if account_id_owned is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found.",
        )

    transactions = db.scalars(
        select(Transaction)
        .where(Transaction.account_id == account_id)
        .order_by(Transaction.created_at.desc(), Transaction.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    return list(transactions)


@router.post(
    "/{account_id}/deposit",
    response_model=TransactionRead,
    status_code=status.HTTP_201_CREATED,
)
def deposit_to_account(
    account_id: int,
    movement: MoneyMovementCreate,
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
) -> TransactionRead:
    try:
        return make_deposit(
            db,
            account_id=account_id,
            customer_id=current_customer.id,
            amount=movement.amount,
            description=movement.description,
        )
    except AccountNotFoundError as exc:
        raise HTTPException(404, "Account not found.") from exc
    except AccountInactiveError as exc:
        raise HTTPException(409, "The account is not active.") from exc


@router.post(
    "/{account_id}/withdraw",
    response_model=TransactionRead,
    status_code=status.HTTP_201_CREATED,
)
def withdraw_from_account(
    account_id: int,
    movement: MoneyMovementCreate,
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
) -> TransactionRead:
    try:
        return make_withdrawal(
            db,
            account_id=account_id,
            customer_id=current_customer.id,
            amount=movement.amount,
            description=movement.description,
        )
    except AccountNotFoundError as exc:
        raise HTTPException(404, "Account not found.") from exc
    except AccountInactiveError as exc:
        raise HTTPException(409, "The account is not active.") from exc
    except InsufficientFundsError as exc:
        raise HTTPException(409, "Insufficient funds.") from exc
