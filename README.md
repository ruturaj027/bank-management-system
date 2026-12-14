# Banking Management System

An educational banking simulation built with Python, FastAPI, SQLAlchemy, MySQL, and a small HTML/CSS/JavaScript dashboard.

This is a portfolio project only. It is not a real bank and must not be used to hold or move real money.

## Current features

- Customer registration with password hashing
- JWT-based customer login
- Savings account creation and account listing
- Deposits and withdrawals with balance checks and transaction records
- Recent transaction history
- Swagger API documentation
- Browser dashboard served by FastAPI

## Requirements

- Python 3.11 or newer
- MySQL 8.x

## Setup on Windows PowerShell

1. Create and activate a virtual environment:

   ```powershell
   py -3 -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. Install the Python dependencies:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

3. Create the local MySQL database and application user. The database should use `utf8mb4`. Give the application user access to this database only.

4. Copy `.env.example` to `.env`, then set the local database password and a private JWT signing key in `.env`. Generate a signing key with:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

   Keep `.env` private. It is excluded from Git.

5. Add the initial roles to the database once:

   ```sql
   INSERT IGNORE INTO roles (name) VALUES ('customer'), ('admin');
   ```

   The application currently uses the `customer` role for registration. Admin APIs are not implemented yet.

## Run the application

From the project root, with the virtual environment active:

```powershell
python -m uvicorn app.main:app --reload
```

- Dashboard: <http://127.0.0.1:8000/>
- Swagger UI: <http://127.0.0.1:8000/docs>
- Health check: <http://127.0.0.1:8000/health>

## Main API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/customers/register` | Register a customer |
| `GET` | `/customers/me` | Get the signed-in customer |
| `POST` | `/auth/login` | Sign in and receive a JWT |
| `GET` | `/accounts` | List the signed-in customer's accounts |
| `POST` | `/accounts` | Open a savings account |
| `POST` | `/accounts/{account_id}/deposit` | Deposit into an owned account |
| `POST` | `/accounts/{account_id}/withdraw` | Withdraw from an owned account |
| `GET` | `/accounts/{account_id}/transactions` | List an owned account's recent transactions |

Protected endpoints require `Authorization: Bearer <access-token>`.

## Project layout

```text
app/                 FastAPI application, models, schemas, and API modules
frontend/            Browser dashboard assets served by FastAPI
requirements.txt     Python dependencies
.env.example         Local configuration template (contains placeholders only)
```

## Development status

Money transfers, idempotency handling, admin APIs, a complete test suite, Docker, and deployment are planned follow-up work. Do not assume those features are present until implemented and verified.
