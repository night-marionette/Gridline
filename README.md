civicsignal/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── dependencies.py
│   │   │
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── reports.py
│   │   │   ├── analytics.py
│   │   │   └── admin.py
│   │   │
│   │   └── services/
│   │       ├── ai.py
│   │       ├── duplicates.py
│   │       └── priority.py
│   │
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── app/
│   │   ├── index.tsx
│   │   ├── login.tsx
│   │   ├── register.tsx
│   │   ├── report.tsx
│   │   ├── reports.tsx
│   │   └── dashboard.tsx
│   │
│   ├── components/
│   │   ├── ReportCard.tsx
│   │   └── StatusBadge.tsx
│   │
│   ├── services/
│   │   └── api.ts
│   │
│   ├── app.json
│   └── package.json
│
└── README.md

fastapi
uvicorn[standard]
sqlalchemy
psycopg[binary]
pydantic[email]
pydantic-settings
python-jose[cryptography]
passlib[bcrypt]
python-multipart
openai
python-dotenv
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

DATABASE_URL=sqlite:///./civicsignal.db

SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

OPENAI_API_KEY=

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./civicsignal.db"
)

connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
        
from sqlalchemy import (
    Column, Integer, String, Text,
    Float, DateTime, ForeignKey
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(
        String(255), unique=True, index=True, nullable=False
    )
    password = Column(String(255), nullable=False)
    role = Column(String(30), default="citizen")
    created_at = Column(DateTime(timezone=True),
                        server_default=func.now())

    reports = relationship("Report", back_populates="owner")


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)

    category = Column(String(80), default="other")
    status = Column(String(50), default="submitted")

    priority = Column(Integer, default=1)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    image_url = Column(String(500), nullable=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    assigned_to = Column(Integer, ForeignKey("users.id"),
                         nullable=True)

    created_at = Column(DateTime(timezone=True),
                        server_default=func.now())

    updated_at = Column(DateTime(timezone=True),
                        onupdate=func.now())

    owner = relationship(
        "User",
        back_populates="reports",
        foreign_keys=[user_id]
    )

from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ReportCreate(BaseModel):
    title: str
    description: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    image_url: Optional[str] = None


class ReportUpdate(BaseModel):
    status: Optional[str] = None
    assigned_to: Optional[int] = None


class ReportResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str
    status: str
    priority: int
    latitude: float
    longitude: float
    image_url: Optional[str]

    class Config:
        from_attributes = True

import os
from datetime import datetime, timedelta, timezone

from jose import jwt
from passlib.context import CryptContext
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str):
    return pwd_context.verify(password, hashed)


def create_access_token(user_id: int):
    expires = datetime.now(timezone.utc) + timedelta(
        minutes=int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
        )
    )

    payload = {
        "sub": str(user_id),
        "exp": expires
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


