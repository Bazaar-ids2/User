from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/usersdb"

engine = create_engine(DATABASE_URL, echo=True)


session_local = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    database = session_local()
    try:
        yield database
    finally:
        database.close()