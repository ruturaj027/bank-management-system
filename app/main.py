from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .routers.accounts import router as accounts_router
from .routers.auth import router as auth_router
from .routers.customers import router as customers_router
from .routers.transactions import router as transactions_router


app = FastAPI(
    title="Banking Management System",
    version="0.1.0",
    description="An educational banking API.",
)

app.include_router(customers_router)
app.include_router(auth_router)
app.include_router(accounts_router)
app.include_router(transactions_router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


frontend_directory = Path(__file__).resolve().parent.parent / "frontend"
app.mount(
    "/",
    StaticFiles(directory=str(frontend_directory), html=True),
    name="frontend",
)
