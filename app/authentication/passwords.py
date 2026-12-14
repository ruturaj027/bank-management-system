from pwdlib import PasswordHash


password_hasher = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    """Return a secure hash of a plain-text password."""
    return password_hasher.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a plain-text password against a stored hash."""
    return password_hasher.verify(plain_password, hashed_password)