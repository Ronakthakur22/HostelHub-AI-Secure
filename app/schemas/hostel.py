# Schemas for complaints, rooms, notices, mess menu and their outputs

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field, field_validator

from app.constants import CATEGORIES, PRIORITIES, STATUSES, AUDIENCES
from app.utils import clean_text


# ---------------- complaints ----------------

class ComplaintCreate(BaseModel):
    category: str
    priority: str = "Medium"
    description: str

    @field_validator("category")
    @classmethod
    def v_category(cls, value):
        value = clean_text(value)
        if value not in CATEGORIES:
            raise ValueError("Category must be one of: " + ", ".join(CATEGORIES))
        return value

    @field_validator("priority")
    @classmethod
    def v_priority(cls, value):
        value = clean_text(value)
        if value not in PRIORITIES:
            raise ValueError("Priority must be Low, Medium or High")
        return value

    @field_validator("description")
    @classmethod
    def v_description(cls, value):
        value = clean_text(value)
        if len(value) < 10 or len(value) > 1000:
            raise ValueError("Description must be 10 to 1000 characters")
        return value


class ComplaintUpdate(BaseModel):
    status: Optional[str] = None
    admin_response: Optional[str] = None

    @field_validator("status")
    @classmethod
    def v_status(cls, value):
        if value is None:
            return None
        value = clean_text(value)
        if value not in STATUSES:
            raise ValueError("Status must be one of: " + ", ".join(STATUSES))
        return value

    @field_validator("admin_response")
    @classmethod
    def v_response(cls, value):
        if value is None:
            return None
        value = clean_text(value)
        if len(value) > 1000:
            raise ValueError("Response can be at most 1000 characters")
        return value


class ComplaintOut(BaseModel):
    id: int
    code: str
    category: str
    priority: str
    status: str
    description: str
    admin_response: str
    student_name: str
    room: str
    created_at: datetime
    resolved_at: Optional[datetime] = None


# ---------------- rooms ----------------

class RoomCreate(BaseModel):
    code: str
    block: str
    floor: str
    capacity: int = Field(ge=1, le=6)
    facilities: str = ""

    @field_validator("code")
    @classmethod
    def v_code(cls, value):
        value = clean_text(value).upper()
        if not value or len(value) > 10 or not all(ch.isalnum() or ch == "-" for ch in value):
            raise ValueError("Room code must be like A-101")
        return value

    @field_validator("block")
    @classmethod
    def v_block(cls, value):
        value = clean_text(value).upper()
        if len(value) < 1 or len(value) > 5 or not value.isalnum():
            raise ValueError("Block must be 1-5 letters or numbers")
        return value

    @field_validator("floor")
    @classmethod
    def v_floor(cls, value):
        value = clean_text(value)
        if len(value) < 1 or len(value) > 20:
            raise ValueError("Floor must be 1-20 characters")
        return value

    @field_validator("facilities")
    @classmethod
    def v_facilities(cls, value):
        # "AC, WiFi" -> "AC,WiFi"
        items = [clean_text(x) for x in value.split(",")]
        items = [x for x in items if x]
        if len(items) > 8 or any(len(x) > 20 for x in items):
            raise ValueError("Maximum 8 facilities, each up to 20 characters")
        return ",".join(items)


class RoomOut(BaseModel):
    id: int
    code: str
    block: str
    floor: str
    capacity: int
    occupied: int
    room_type: str
    facilities: List[str]
    occupants: List[str]


# ---------------- notices ----------------

class NoticeCreate(BaseModel):
    title: str
    body: str
    pinned: bool = False
    audience: str = "everyone"

    @field_validator("title")
    @classmethod
    def v_title(cls, value):
        value = clean_text(value)
        if len(value) < 3 or len(value) > 150:
            raise ValueError("Title must be 3 to 150 characters")
        return value

    @field_validator("body")
    @classmethod
    def v_body(cls, value):
        value = clean_text(value)
        if len(value) < 5 or len(value) > 2000:
            raise ValueError("Message must be 5 to 2000 characters")
        return value

    @field_validator("audience")
    @classmethod
    def v_audience(cls, value):
        value = clean_text(value)
        if value not in AUDIENCES:
            raise ValueError("Audience must be everyone or admin")
        return value


class NoticeOut(BaseModel):
    id: int
    title: str
    body: str
    pinned: bool
    audience: str
    posted_by: str
    created_at: datetime


# ---------------- mess menu ----------------

class MessUpdate(BaseModel):
    breakfast: str
    lunch: str
    snacks: str
    dinner: str

    @field_validator("breakfast", "lunch", "snacks", "dinner")
    @classmethod
    def v_meal(cls, value):
        value = clean_text(value)
        if len(value) < 1 or len(value) > 200:
            raise ValueError("Each meal must be 1 to 200 characters")
        return value


class MessOut(BaseModel):
    day: str
    breakfast: str
    lunch: str
    snacks: str
    dinner: str


# ---------------- students ----------------

class StudentOut(BaseModel):
    id: int
    student_code: str
    full_name: str
    email: str
    course: str
    year: str
    contact: str
    room: Optional[str] = None
    join_date: Optional[datetime] = None


# ---------------- security events ----------------

class EventOut(BaseModel):
    id: int
    event_type: str
    severity: str
    user_name: Optional[str] = None
    ip: str
    detail: str
    risk_score: Optional[int] = None
    created_at: datetime
