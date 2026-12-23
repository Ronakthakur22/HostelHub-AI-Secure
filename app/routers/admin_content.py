# Admin: notices and mess menu

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.constants import DAYS
from app.database import get_db
from app.models import Notice, MessMenu
from app.schemas.hostel import NoticeCreate, NoticeOut, MessUpdate, MessOut
from app.security.dependencies import require_admin
from app.services.events import log_audit
from app.services.queries import visible_notices, notice_to_dict, get_mess_menu, mess_to_dict

router = APIRouter(prefix="/api/admin", tags=["Admin - Notices & Mess"])


@router.get("/notices", response_model=List[NoticeOut])
def list_notices(db: Session = Depends(get_db), admin=Depends(require_admin)):
    return [notice_to_dict(n) for n in visible_notices(db, admin)]


@router.post("/notices", response_model=NoticeOut, status_code=201)
def post_notice(data: NoticeCreate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    notice = Notice(title=data.title, body=data.body, pinned=data.pinned,
                    audience=data.audience, posted_by=admin.full_name)
    db.add(notice)
    log_audit(db, admin, "posted notice", data.title[:60])
    db.commit()
    return notice_to_dict(notice)


@router.post("/notices/{notice_id}/toggle-pin", response_model=NoticeOut)
def toggle_pin(notice_id: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    notice = db.get(Notice, notice_id)
    if notice is None:
        raise HTTPException(status_code=404, detail="Notice not found")
    notice.pinned = not notice.pinned
    log_audit(db, admin, "pinned notice" if notice.pinned else "unpinned notice", notice.title[:60])
    db.commit()
    return notice_to_dict(notice)


@router.delete("/notices/{notice_id}")
def delete_notice(notice_id: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    notice = db.get(Notice, notice_id)
    if notice is None:
        raise HTTPException(status_code=404, detail="Notice not found")
    title = notice.title
    db.delete(notice)
    log_audit(db, admin, "deleted notice", title[:60])
    db.commit()
    return {"message": "Notice deleted"}


@router.get("/mess", response_model=List[MessOut])
def list_mess(db: Session = Depends(get_db), admin=Depends(require_admin)):
    return [mess_to_dict(m) for m in get_mess_menu(db)]


@router.put("/mess/{day}", response_model=MessOut)
def update_mess(day: str, data: MessUpdate, db: Session = Depends(get_db),
                admin=Depends(require_admin)):
    if day not in DAYS:
        raise HTTPException(status_code=404, detail="Unknown day")
    row = db.query(MessMenu).filter(MessMenu.day == day).first()
    if row is None:
        row = MessMenu(day=day)
        db.add(row)
    row.breakfast = data.breakfast
    row.lunch = data.lunch
    row.snacks = data.snacks
    row.dinner = data.dinner
    log_audit(db, admin, "updated mess menu", day)
    db.commit()
    return mess_to_dict(row)
