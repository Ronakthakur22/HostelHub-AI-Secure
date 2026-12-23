# Admin: SQL reports as JSON (the HTML page is in pages.py)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.security.dependencies import require_admin
from app.services.reports import run_reports

router = APIRouter(prefix="/api/admin", tags=["Admin - Dashboard & Security"])


@router.get("/reports")
def reports(db: Session = Depends(get_db), admin=Depends(require_admin)):
    return run_reports(db)
