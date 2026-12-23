# Tables for hostel things: rooms, complaints, notices, mess menu

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship

from app.constants import DAYS
from app.database import Base
from app.utils import now_utc


class Room(Base):
    __tablename__ = "rooms"
    __table_args__ = (
        CheckConstraint("capacity BETWEEN 1 AND 6", name="ck_rooms_capacity"),
    )

    id = Column(Integer, primary_key=True)
    code = Column(String(10), unique=True, nullable=False)    # like A-101
    block = Column(String(5), nullable=False)
    floor = Column(String(20), nullable=False)
    capacity = Column(Integer, nullable=False)

    students = relationship("Student", back_populates="room")
    # Facilities are NOT stored as text like "AC,WiFi" (that would break First Normal Form).
    # They live in their own tables: facilities  <-  room_facilities  ->  rooms  (many-to-many)
    room_facilities = relationship("RoomFacility", back_populates="room",
                                   order_by="RoomFacility.position",
                                   cascade="all, delete-orphan")

    # We do NOT store "occupied" in the table. We count the students instead.
    # This way the number can never go out of sync.
    @property
    def occupied(self):
        return len(self.students)

    @property
    def room_type(self):
        names = {1: "Single Room", 2: "Double Room", 3: "Triple Room"}
        return names.get(self.capacity, str(self.capacity) + "-Bed Room")

    @property
    def facility_list(self):
        return [link.facility.name for link in self.room_facilities]


class Facility(Base):
    # one row for every kind of facility (AC, WiFi, TV ...). The name is stored only once.
    __tablename__ = "facilities"

    id = Column(Integer, primary_key=True)
    name = Column(String(30), unique=True, nullable=False)

    room_links = relationship("RoomFacility", back_populates="facility",
                              cascade="all, delete-orphan")


class RoomFacility(Base):
    # junction table for the many-to-many relation between rooms and facilities.
    # Its primary key is COMPOSITE: (room_id, facility_id)
    __tablename__ = "room_facilities"

    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="CASCADE"), primary_key=True)
    facility_id = Column(Integer, ForeignKey("facilities.id", ondelete="CASCADE"), primary_key=True)
    position = Column(Integer, nullable=False, default=0)     # keeps the order the admin typed

    room = relationship("Room", back_populates="room_facilities")
    facility = relationship("Facility", back_populates="room_links")


class Complaint(Base):
    __tablename__ = "complaints"
    __table_args__ = (
        CheckConstraint("priority IN ('Low', 'Medium', 'High')", name="ck_complaints_priority"),
        CheckConstraint("status IN ('Pending', 'In Progress', 'Resolved')", name="ck_complaints_status"),
        # a resolved date is only allowed when the complaint really is Resolved
        CheckConstraint("resolved_at IS NULL OR status = 'Resolved'", name="ck_complaints_resolved_date"),
        Index("ix_complaints_student_id", "student_id"),
        Index("ix_complaints_status_created", "status", "created_at"),    # composite index
    )

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    category = Column(String(30), nullable=False)
    priority = Column(String(10), nullable=False, default="Medium")
    status = Column(String(20), nullable=False, default="Pending")
    description = Column(Text, nullable=False)
    admin_response = Column(Text, default="")
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc)
    resolved_at = Column(DateTime, nullable=True)

    student = relationship("Student", back_populates="complaints")

    @property
    def code(self):
        # id 1 -> CMP001
        return "CMP" + str(self.id).zfill(3)


class Notice(Base):
    __tablename__ = "notices"
    __table_args__ = (
        CheckConstraint("audience IN ('everyone', 'admin')", name="ck_notices_audience"),
        Index("ix_notices_pinned_created", "pinned", "created_at"),
    )

    id = Column(Integer, primary_key=True)
    title = Column(String(150), nullable=False)
    body = Column(Text, nullable=False)
    pinned = Column(Boolean, default=False)
    audience = Column(String(10), default="everyone")   # "everyone" or "admin" (staff only)
    posted_by = Column(String(100), default="Admin")
    created_at = Column(DateTime, default=now_utc)


class MessMenu(Base):
    __tablename__ = "mess_menu"
    __table_args__ = (
        CheckConstraint("day IN (" + ", ".join("'" + d + "'" for d in DAYS) + ")", name="ck_mess_menu_day"),
    )

    id = Column(Integer, primary_key=True)
    day = Column(String(10), unique=True, nullable=False)
    breakfast = Column(String(200), default="")
    lunch = Column(String(200), default="")
    snacks = Column(String(200), default="")
    dinner = Column(String(200), default="")
