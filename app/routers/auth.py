from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..authentication.passwords import verify_password
from ..authentication.tokens import create_access_token
from ..database import get_db
from ..models import Customer
from ..schemas import LoginRequest, TokenResponse


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    email = str(credentials.email).strip().lower()

    customer = db.scalar(
        select(Customer).where(Customer.email == email)
    )

    if (
        customer is None
        or not customer.is_active
        or not verify_password(credentials.password, customer.hashed_password)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(subject=str(customer.id))

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
    )