# Gridline

**Send the right crew where it matters most.**

An urgent leak can arrive while every crew is already assigned. Gridline classifies resident reports and simulates how dispatchers can assign or redirect crews based on skills, availability, travel time, and repair deadlines.

[See the dispatch demo](#watch-the-crew-redirect) · [Explore the complaint classifier](01_civicmodel.ipynb) · [Developer setup](#developer-setup)

## Watch the crew redirect

A crew is travelling to a pothole when a water leak is reported at minute 3. The response deadline is minute 5. **Gridline redirects the crew and starts the repair 1 minute after the report. First-come, first-served (FIFO) dispatch takes 25 minutes.**

```mermaid
flowchart TD
    Report("Minute 3 · Water leak reported")
    Report --> Gridline("Gridline redirects the crew")
    Report --> FIFO("FIFO keeps the crew on the pothole")
    Gridline --> Early("Minute 4 · Leak repair starts")
    FIFO --> Late("Minute 28 · Leak repair starts")
```

## What changed across 30 simulated shifts

Both policies received the same incidents and crew availability in every shift. The upper curve is Gridline. Each point shows the share of all 294 urgent incidents whose repairs had started within that many minutes of being reported. At 20 minutes, Gridline had started **76.2%** versus **44.9%** for FIFO.

```mermaid
xychart-beta
    title "How quickly urgent repairs got started"
    x-axis "Minutes after the report" 0 --> 60
    y-axis "Urgent incidents started (%)" 0 --> 100
    line [0.0, 15.3, 44.2, 66.0, 76.2, 82.3, 85.4, 86.1, 86.4, 86.4, 86.4, 87.4, 87.8]
    line [0.0, 7.8, 23.5, 36.4, 44.9, 51.0, 57.1, 63.3, 66.3, 70.1, 72.1, 73.8, 75.5]
```

| Metric | FIFO | Gridline |
| --- | ---: | ---: |
| Average wait for urgent repairs that started | 25.4 min | **12.5 min** |
| Urgent repairs unstarted at shift end | 1.73 per shift | **1.17 per shift** |
| Crew travel | 122.0 km per shift | **115.5 km per shift** |

Response time is measured from report to repair start. The unstarted count shows how many urgent incidents were still waiting at shift end. These are simulation results.

## How Gridline reads a report

The classifier uses the words and phrases in a report to predict one of **seven service categories**. It recorded **90.66% category accuracy** on **24,830 held-out reports** from San Diego's Get It Done dataset. The model uses TF-IDF and logistic regression. A separate set of keyword rules assigns urgency.

```mermaid
pie showData
    title Category predictions on 24,830 held-out reports
    "Correct category" : 22511
    "Incorrect category" : 2319
```

F1 combines how often a category prediction is correct with how many examples of that category the classifier finds. Macro F1 was **0.86**, with each category weighted equally. **Drainage** was the hardest category. These scores measure category prediction.

<details>
<summary>F1 score by service category</summary>

| Category | F1 |
| --- | ---: |
| Waste & Sanitation | 0.96 |
| Traffic Systems | 0.90 |
| Graffiti | 0.89 |
| Roads & Street Infrastructure | 0.88 |
| Lighting | 0.87 |
| Parks & Public Spaces | 0.85 |
| Drainage | 0.67 |

</details>

## Try it

- **Dispatch demo:** Open `Gridline-Colab.ipynb` in Colab and choose **Runtime → Run all**. It shows the redirect and exports the timeline, chart, and JSON results.
- **Classifier:** Open [01_civicmodel.ipynb](01_civicmodel.ipynb) to review training, evaluation, and error analysis, or export the model.
- **Local engine:** With Python 3.10 or newer, run:

```bash
python gridline.py run example_scenario.json
python -m unittest -v
```

The default dispatch demo uses a captured classification. The notebook includes an optional live Prune cell that requires credentials. Connecting the trained classifier to live dispatch still requires mapping its broad categories and text urgency labels to the API format. [Developer setup and integration notes](#developer-setup)

## Developer setup

<details>
<summary>Classifier, website and API setup</summary>

## Classifier setup

Open `01_civicmodel.ipynb` in Colab. The notebook uses public [San Diego Get It Done reports](https://seshat.datasd.org/get_it_done_reports/get_it_done_requests_closed_2026_datasd.csv). After cleaning and deduplicating the reports, it splits 124,150 records into 99,320 training and 24,830 held-out test reports. Its export cell downloads a ZIP with `gridline_ai.py` and `gridline_classifier.joblib`.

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

</details>
