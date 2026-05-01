from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.db.base import Base
from app.db.session import engine

# Import all models so SQLAlchemy registers them with Base before create_all
from app.models.user import User  # noqa: F401
from app.models.tag import Tag  # noqa: F401
from app.models.journal import JournalEntry, entry_tags  # noqa: F401
from app.models.summary import WeeklySummary  # noqa: F401
from app.models.session import UserSession  # noqa: F401

from app.api import auth, journal, tags, summary, insights

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Personal Journal API",
    description="A personal journaling API with mood tracking, tagging, and weekly summaries.",
    version="2.0.0",
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(journal.router)
app.include_router(tags.router)
app.include_router(summary.router)
app.include_router(insights.router)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/static/login.html")
