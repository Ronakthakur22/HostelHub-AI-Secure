# Room rules: never put more students in a room than its capacity

from sqlalchemy import func

from app.models import Room, Student, Facility, RoomFacility


def room_to_dict(room):
    return {
        "id": room.id,
        "code": room.code,
        "block": room.block,
        "floor": room.floor,
        "capacity": room.capacity,
        "occupied": room.occupied,
        "room_type": room.room_type,
        "facilities": room.facility_list,
        "occupants": [s.user.full_name for s in room.students],
    }


def assign_room(db, student, room_code):
    # room_code "" means: take the student out of any room
    # raises ValueError if the room does not exist or is full
    if not room_code:
        student.room_id = None
        return

    # with_for_update() locks the row on PostgreSQL so two admins
    # cannot fill the last bed at the same time (SQLite ignores it)
    room = db.query(Room).filter(Room.code == room_code).with_for_update().first()
    if room is None:
        raise ValueError("Room " + room_code + " does not exist")

    if student.room_id == room.id:
        return                      # already in this room

    # count students in the room right now
    people_inside = db.query(Student).filter(Student.room_id == room.id).count()
    if people_inside >= room.capacity:
        raise ValueError("Room " + room.code + " is full (" + str(room.capacity) + "/" + str(room.capacity) + ")")

    student.room_id = room.id


def set_room_facilities(db, room, facilities_text):
    # facilities_text looks like "AC, WiFi, TV".
    # Each facility name is stored ONCE in the facilities table and linked to the room
    # through the junction table room_facilities (many-to-many).
    names = [name.strip() for name in (facilities_text or "").split(",") if name.strip()]

    db.flush()                                   # make sure the room already has an id
    db.query(RoomFacility).filter(RoomFacility.room_id == room.id).delete()
    db.flush()
    db.expire(room, ["room_facilities"])

    seen = set()
    position = 0
    for name in names:
        key = name.lower()
        if key in seen:
            continue                             # "wifi" typed twice is saved once
        seen.add(key)

        facility = db.query(Facility).filter(func.lower(Facility.name) == key).first()
        if facility is None:
            facility = Facility(name=name)
            db.add(facility)
            db.flush()
        db.add(RoomFacility(room_id=room.id, facility_id=facility.id, position=position))
        position += 1

    db.flush()
    db.expire(room, ["room_facilities"])
