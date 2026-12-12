# Gridline

Gridline helps municipal dispatchers decide which incident needs attention first and which crew can respond. A resident reports a problem, a classifier suggests a category and urgency, and the dispatch simulator weighs crew skills, availability, distance, and deadlines.

## Complaint classifier

The [classifier notebook](01_civicmodel.ipynb) trains a text model on public [San Diego Get It Done reports](https://seshat.datasd.org/get_it_done_reports/get_it_done_requests_closed_2026_datasd.csv). It uses TF-IDF to turn report text into features and logistic regression to predict one of seven service categories. After cleaning and deduplicating the reports, the notebook splits the 124,150 examples into 99,320 training reports and 24,830 held-out test reports.

| Classification metric | Held-out result |
| --- | ---: |
| Accuracy | 90.66% |
| Macro F1 | 0.86 |
| Drainage F1 | 0.67 |

Drainage was the hardest category by F1. The notebook also assigns a separate urgency label using keyword rules. The accuracy and F1 scores above measure **service category classification**.

To train and export the classifier, open `01_civicmodel.ipynb` in Colab and run the notebook. The export cell downloads a ZIP containing `gridline_ai.py` and `gridline_classifier.joblib`.

## Dispatch demo

In the demo, a crew is travelling to a pothole when a water leak is reported at minute 3. Gridline redirects the qualified crew and the repair starts at minute 4. With first-come, first-served dispatch, the same repair starts at minute 28.

| Metric | First-come, first-served | Gridline |
| --- | ---: | ---: |
| Average wait for urgent repairs that started | 25.4 min | 12.5 min |
| Urgent repairs unstarted at shift end | 1.73 per shift | 1.17 per shift |
| Crew travel | 122.0 km per shift | 115.5 km per shift |

These figures come from **30 simulated shifts**. The default demo uses a captured classification. The separate live Prune option requires credentials.

## Run the dispatch demo

Open `Gridline-Colab.ipynb` in Google Colab and select **Runtime → Run all**. The notebook shows the dispatch timeline and comparison charts, then exports JSON, CSV, and PNG files.

If you have the standalone Python engine files, run the same example from their directory with Python 3.10 or newer.

```bash
python gridline.py run example_scenario.json
python -m unittest -v
```

## Website scaffold

The website draft separates its FastAPI backend from its TypeScript frontend. The existing folder and SQLite database names use `civicsignal`.

| Location | Purpose |
| --- | --- |
| `backend/app/` | FastAPI entry point, database setup, SQLAlchemy models, request and response schemas, auth helpers, and dependencies |
| `backend/app/routers/` | Authentication, reports, analytics, and admin routes |
| `backend/app/services/` | AI classification, duplicate detection, and prioritisation |
| `frontend/app/` | Home, sign-in, registration, report submission, report list, and dashboard screens |
| `frontend/components/` | Report cards and status badges |
| `frontend/services/api.ts` | Frontend API client |

### Backend setup

From the website repository root, create a virtual environment inside `backend`.

```bash
cd backend
python -m venv .venv
```

Activate it with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS or Linux. Then install the dependencies.

```bash
pip install -r requirements.txt
```

Create `backend/.env` locally using the template below. Set a long random value for `SECRET_KEY`. Fill in `OPENAI_API_KEY` when using the website's OpenAI classifier. Keep the real `.env` out of Git.

```dotenv
DATABASE_URL=sqlite:///./civicsignal.db
SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
OPENAI_API_KEY=
```

If the website's `backend/app/main.py` exposes the FastAPI application as `app`, start it from `backend` with:

```bash
python -m uvicorn app.main:app --reload
```

### Frontend setup

From the website repository root, run `cd frontend` and `npm install`. Use the start script defined in `frontend/package.json`.

### Connect the dispatch engine

Start the standalone dispatch API from the engine directory. It defaults to port 8000, so use a different port if the website backend is already using it.

```bash
python gridline_bridge.py --port 8001
```

Test `POST /api/gridline/classified` with `classified_request.json`. The expected response in `classified_result.json` includes metrics for both policies, incident and crew states, and a dispatch event log.

The classifier notebook outputs broad service categories and the urgency labels `Low`, `Medium`, `High`, and `Critical`. Before using that model for live dispatch, add a mapping from its categories to dispatch category IDs and from its urgency labels to the engine's integer scale of 1–5. Broad labels such as **Roads & Street Infrastructure** need special care because they include potholes, sidewalks, and other road issues. The bundled dispatch demo can run independently while this mapping and the website integration are being verified.

## Backend reference

The original draft's dependencies and Python snippets are available below.

<details>
<summary>requirements.txt</summary>

```text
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
```

</details>

<details>
<summary>backend/app/database.py</summary>

```python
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
```

</details>

<details>
<summary>backend/app/models.py</summary>

```python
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
```

</details>

<details>
<summary>backend/app/schemas.py</summary>

```python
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
```

</details>

<details>
<summary>backend/app/security.py</summary>

```python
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
```

</details>

