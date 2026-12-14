from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies.authentication import get_current_customer
from ..models import Customer
from ..schemas import CustomerCreate, CustomerRead
from ..services.customers import (
    CustomerAlreadyExistsError,
    CustomerRoleMissingError,
    register_customer as create_customer,
)


router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/me", response_model=CustomerRead)
def read_current_customer(
    current_customer: Customer = Depends(get_current_customer),
) -> CustomerRead:
    return current_customer


@router.post(
    "/register",
    response_model=CustomerRead,
    status_code=status.HTTP_201_CREATED,
)
def register_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
) -> CustomerRead:
    try:
        return create_customer(
            db,
            full_name=customer_data.full_name,
            email=str(customer_data.email),
            phone=customer_data.phone,
            password=customer_data.password,
        )
    except CustomerAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A customer with this email already exists.",
        ) from exc
    except CustomerRoleMissingError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The customer role is not configured in the database.",
        ) from exc
