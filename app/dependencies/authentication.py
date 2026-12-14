from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from ..authentication.tokens import decode_access_token
from ..database import get_db
from ..models import Customer


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_customer(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Customer:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Valid authentication credentials are required.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = decode_access_token(credentials.credentials)
    except InvalidTokenError:
        raise unauthorized

    subject = payload.get("sub")
    if not isinstance(subject, str):
        raise unauthorized

    try:
        customer_id = int(subject)
    except ValueError:
        raise unauthorized

    customer = db.get(Customer, customer_id)
    if customer is None or not customer.is_active:
        raise unauthorized

    return customer