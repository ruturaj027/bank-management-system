import os
from collections.abc import Generator 

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine 
from sqlalchemy.orm import DeclarativeBase, Session,sessionmaker

load_dotenv()

def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f'Missing requirement environment variable: {name}')
    return value

database_url = URL.create(
    drivername='mysql+pymysql',
    username=required_env('DB_USER'),
    password=required_env('DB_PASSWORD'),
    host=required_env('DB_HOST'),   
    port=int(required_env('DB_PORT')),
    database=required_env('DB_NAME'),
)

engine = create_engine(database_url, echo=True, future=True)

sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db() -> Generator[Session, None, None]:
    session = sessionLocal()
    try:
        yield session
    finally:
        session.close()