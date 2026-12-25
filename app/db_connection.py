
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured")

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    echo=False
)

# Database session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# Base class for ORM models
Base = declarative_base()


def test_database_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version()"))

            print("PostgreSQL connection successful!")
            print(result.scalar())

    except Exception as error:
        print("Database connection failed!")
        print(error)
        raise
