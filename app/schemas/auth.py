# Schemas = the shape of data coming IN and going OUT of the API.
# Pydantic checks them automatically.

from pydantic import BaseModel, Field, field_validator

from app.schemas.validators import (check_name, check_email, check_phone, check_course,
                                    check_year, check_room_code, check_password)
from app.utils import clean_text


class LoginRequest(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value):
        return clean_text(value).lower()


class StudentFields(BaseModel):
    # fields shared by register / admin create / admin edit
    full_name: str
    course: str
    year: str
    contact: str = ""

    @field_validator("full_name")
    @classmethod
    def v_name(cls, value):
        return check_name(value)

    @field_validator("course")
    @classmethod
    def v_course(cls, value):
        return check_course(value)

    @field_validator("year")
    @classmethod
    def v_year(cls, value):
        return check_year(value)

    @field_validator("contact")
    @classmethod
    def v_contact(cls, value):
        return check_phone(value)


class RegisterRequest(StudentFields):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def v_email(cls, value):
        return check_email(value)

    @field_validator("password")
    @classmethod
    def v_password(cls, value):
        return check_password(value)


class StudentCreate(RegisterRequest):
    room_code: str = ""

    @field_validator("room_code")
    @classmethod
    def v_room(cls, value):
        return check_room_code(value)


class StudentUpdate(StudentFields):
    room_code: str = ""

    @field_validator("room_code")
    @classmethod
    def v_room(cls, value):
        return check_room_code(value)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str

    @field_validator("new_password")
    @classmethod
    def v_new(cls, value):
        return check_password(value)


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
