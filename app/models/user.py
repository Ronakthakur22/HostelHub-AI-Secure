# Tables for people: users, student profiles and login sessions

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship

from app.constants import YEARS
from app.database import Base
from app.utils import now_utc


class User(Base):
    # every person who can log in (student or admin)
    __tablename__ = "users"
    __table_args__ = (
        # domain integrity: the DATABASE itself refuses any other role
        CheckConstraint("role IN ('student', 'admin')", name="ck_users_role"),
    )

    id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(254), unique=True, index=True, nullable=False)
    password_hash = Column(String(200), nullable=False)   # NEVER the real password
    role = Column(String(20), nullable=False, default="student")  # "student" or "admin"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=now_utc)

    # one user has one student profile (admins have none)
    student = relationship("Student", back_populates="user", uselist=False,
                           cascade="all, delete-orphan")
    sessions = relationship("LoginSession", cascade="all, delete-orphan")


class Student(Base):
    # extra details that only students have
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint("year IN (" + ", ".join("'" + y + "'" for y in YEARS) + ")", name="ck_students_year"),
        CheckConstraint("contact = '' OR LENGTH(contact) = 10", name="ck_students_contact"),
        Index("ix_students_room_id", "room_id"),       # fast "who lives in this room?"
    )

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                     unique=True, nullable=False)
    student_code = Column(String(10), unique=True, nullable=False)   # like S001
    course = Column(String(60), nullable=False)
    year = Column(String(20), nullable=False)
    contact = Column(String(15), default="")
    join_date = Column(DateTime, default=now_utc)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="SET NULL"), nullable=True)

    user = relationship("User", back_populates="student")
    room = relationship("Room", back_populates="students")
    complaints = relationship("Complaint", back_populates="student",
                              cascade="all, delete-orphan")


class LoginSession(Base):
    # one row for every logged in browser
    __tablename__ = "sessions"
    __table_args__ = (
        Index("ix_sessions_user_id", "user_id"),
    )

    id = Column(Integer, primary_key=True)
    token_hash = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=now_utc)
    expires_at = Column(DateTime, nullable=False)
