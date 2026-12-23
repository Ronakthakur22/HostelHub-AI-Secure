# Admin: manage rooms

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Room
from app.schemas.hostel import RoomCreate, RoomOut
from app.security.dependencies import require_admin
from app.services.events import log_audit
from app.services.room_service import room_to_dict, set_room_facilities

router = APIRouter(prefix="/api/admin/rooms", tags=["Admin - Rooms"])


@router.get("", response_model=List[RoomOut])
def list_rooms(db: Session = Depends(get_db), admin=Depends(require_admin)):
    return [room_to_dict(r) for r in db.query(Room).order_by(Room.code).all()]


@router.post("", response_model=RoomOut, status_code=201)
def add_room(data: RoomCreate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    if db.query(Room).filter(Room.code == data.code).first() is not None:
        raise HTTPException(status_code=409, detail="Room " + data.code + " already exists")
    room = Room(code=data.code, block=data.block, floor=data.floor, capacity=data.capacity)
    db.add(room)
    set_room_facilities(db, room, data.facilities)
    log_audit(db, admin, "added room", data.code)
    db.commit()
    return room_to_dict(room)


@router.put("/{room_id}", response_model=RoomOut)
def edit_room(room_id: int, data: RoomCreate, db: Session = Depends(get_db),
              admin=Depends(require_admin)):
    room = db.get(Room, room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")

    # cannot make the room smaller than the number of students inside
    if data.capacity < room.occupied:
        raise HTTPException(status_code=400,
                            detail="Capacity cannot be less than current occupancy (" + str(room.occupied) + ")")

    other = db.query(Room).filter(Room.code == data.code, Room.id != room.id).first()
    if other is not None:
        raise HTTPException(status_code=409, detail="Room " + data.code + " already exists")

    room.code = data.code
    room.block = data.block
    room.floor = data.floor
    room.capacity = data.capacity
    set_room_facilities(db, room, data.facilities)
    log_audit(db, admin, "edited room", room.code)
    try:
        db.commit()
    except IntegrityError:               # the database trigger stopped an invalid capacity
        db.rollback()
        raise HTTPException(status_code=409, detail="The database refused this change.")
    return room_to_dict(room)


@router.delete("/{room_id}")
def delete_room(room_id: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    room = db.get(Room, room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    if room.occupied > 0:
        raise HTTPException(status_code=409, detail="Room is not empty. Move the students out first.")
    code = room.code
    db.delete(room)
    log_audit(db, admin, "deleted room", code)
    db.commit()
    return {"message": "Room deleted"}
