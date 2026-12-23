# ================================================
# seed_demo_data.py - puts DEMO data in the database
#
# This is the data that used to live in data.js.
# It is kept in a separate script so demo data never mixes with real data.
#
# Run from the project folder:
#     python scripts/seed_demo_data.py            (only if the database is empty)
#     python scripts/seed_demo_data.py --reset    (deletes everything first!)
#
# The demo passwords are for local testing ONLY.
# You can choose your own with the DEMO_ADMIN_PASSWORD and DEMO_STUDENT_PASSWORD
# environment variables. This script refuses to run when APP_ENV=production.
# ================================================

import os
import sys
from datetime import datetime

# lets us run this file directly (python scripts/seed_demo_data.py)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import settings                                    # noqa: E402
from app.database import SessionLocal, engine, Base, create_tables  # noqa: E402
from app.db_extras import drop_db_objects                          # noqa: E402
from app.models import (User, Room, Complaint, Notice, MessMenu, KnowledgeDoc)  # noqa: E402
from app.security.passwords import hash_password                   # noqa: E402
from app.services.room_service import set_room_facilities          # noqa: E402
from app.services.student_service import create_student_account    # noqa: E402

DEMO_ADMIN_EMAIL = "admin@demo.com"


def demo_admin_password():
    return os.getenv("DEMO_ADMIN_PASSWORD") or "admin123"


def demo_student_password():
    return os.getenv("DEMO_STUDENT_PASSWORD") or "student123"


def when(text):
    # "18 July 2025" -> datetime
    return datetime.strptime(text, "%d %B %Y")


# ---------------- the demo data (copied from the old data.js) ----------------

ROOMS = [
    # code, block, floor, capacity, facilities
    ("A-101", "A", "1st Floor", 2, "AC,WiFi"),
    ("A-102", "A", "1st Floor", 2, "WiFi"),
    ("A-103", "A", "1st Floor", 3, "WiFi"),
    ("B-201", "B", "2nd Floor", 1, "AC,WiFi,TV"),
    ("B-202", "B", "2nd Floor", 2, "AC,WiFi"),
    ("B-204", "B", "2nd Floor", 2, "WiFi"),
    ("C-301", "C", "3rd Floor", 2, "AC,WiFi"),
    ("C-302", "C", "3rd Floor", 3, "WiFi"),
]

STUDENTS = [
    # name, email, course, year, contact, room, join date
    ("Rahul Sharma", "student@demo.com", "B.Tech CSE", "2nd Year", "9876543210", "A-101", "15 July 2024"),
    ("Priya Patel", "priya@demo.com", "B.Tech ECE", "3rd Year", "9876543211", "B-204", "12 July 2023"),
    ("Arjun Mehta", "arjun@demo.com", "B.Tech ME", "1st Year", "9876543212", "A-103", "10 July 2025"),
    ("Sneha Reddy", "sneha@demo.com", "BCA", "2nd Year", "9876543213", "C-301", "18 July 2024"),
    ("Karan Singh", "karan@demo.com", "B.Tech IT", "4th Year", "9876543214", "B-202", "14 July 2022"),
    ("Ananya Iyer", "ananya@demo.com", "MCA", "1st Year", "9876543215", "", "20 July 2025"),
]

COMPLAINTS = [
    # student index, category, priority, status, description, response, date, resolved date
    (0, "Electrical", "High", "Pending", "Fan not working since 2 days, please fix urgently", "", "18 July 2025", None),
    (1, "Plumbing", "High", "In Progress", "Water leakage from bathroom tap, wasting water", "Plumber assigned. He will visit tomorrow.", "17 July 2025", None),
    (2, "Cleaning", "Medium", "Resolved", "Room not cleaned for 3 days, need immediate cleaning", "Room was cleaned on 16 July.", "15 July 2025", "16 July 2025"),
    (3, "WiFi", "Medium", "Pending", "Internet very slow, keeps disconnecting every hour", "", "19 July 2025", None),
    (4, "Furniture", "Low", "In Progress", "Chair is broken, need replacement", "New chair ordered.", "16 July 2025", None),
]

NOTICES = [
    ("Electricity Maintenance Sunday",
     "Power will be off from 2 PM to 5 PM on Sunday 20 July. Please charge your devices in advance and plan accordingly.",
     True, "everyone", "Admin", "18 July 2025"),
    ("Hostel Fee Last Date - July 25",
     "Hostel fee for Semester 5 must be paid by July 25, 2025. A late fee of Rs 500 will be charged after the due date. Pay at the hostel office.",
     True, "everyone", "Admin", "17 July 2025"),
    ("Guest Entry Policy Updated",
     "Guests are now allowed only between 10 AM and 8 PM. All guests must register at the gate with a valid ID. No overnight guests allowed.",
     False, "everyone", "Warden", "15 July 2025"),
    ("Annual Sports Day Registrations Open",
     "Register for Annual Sports Day events before July 22. Events include cricket, badminton, chess, and table tennis. Contact the sports secretary to register.",
     False, "everyone", "Admin", "14 July 2025"),
    # a staff-only notice (students must never see this one)
    ("Staff Meeting: Night Inspection Roster",
     "Wardens will meet on Friday to fix the night inspection roster for August. Bring the list of rooms with repeated complaints.",
     False, "admin", "Admin", "18 July 2025"),
]

MESS = {
    "Monday": ("Aloo Poha + Masala Chai", "Dal Tadka + Steamed Rice + Roti + Salad", "Samosa + Tea", "Paneer Butter Masala + Naan + Dal"),
    "Tuesday": ("Idli (4 pcs) + Sambar + Coconut Chutney", "Rajma + Steamed Rice + Roti + Salad", "Vada Pav + Tea", "Aloo Gobi + Roti + Dal + Rice"),
    "Wednesday": ("Upma + Banana + Juice", "Chole Bhature", "Biscuits + Cold Drink", "Mix Vegetable + Roti + Khichdi"),
    "Thursday": ("Aloo Paratha (2 pcs) + Curd + Pickle", "Dal Makhani + Steamed Rice + Roti", "Bread Pakora + Tea", "Kadhi Pakora + Rice + Roti"),
    "Friday": ("Puri (4 pcs) + Aloo Bhaji", "Chana Masala + Rice + Roti", "Nachos + Nimbu Pani", "Dal Fry + Jeera Rice + Roti"),
    "Saturday": ("Masala Dosa + Sambar + Chutney", "Veg Biryani + Raita + Salad", "Instant Noodles + Tea", "Dum Aloo + Roti + Salad"),
    "Sunday": ("Puri + Suji Halwa + Pickle", "Special Sunday Thali (full meal)", "Ice Cream", "Shahi Paneer + Naan + Kheer"),
}

# Documents for the AI assistant.
# SAMPLE TEXT: replace it with the real rules of your hostel.
KNOWLEDGE = [
    # ----- public (every logged in user can read) -----
    ("Guest policy", "rules",
     "Guests are allowed only between 10 AM and 8 PM. Every guest must register at the gate with a valid ID. "
     "Overnight guests are not allowed.", "public"),
    ("Hostel timings", "rules",
     "The main gate closes at 10 PM. If you will be late, take permission from the warden before 8 PM. "
     "Silence hours for studying are from 10 PM to 6 AM.", "public"),
    ("Room rules", "rules",
     "Students cannot change rooms without the warden's written permission. A room cannot hold more students than its capacity. "
     "Heaters and cooking appliances are not allowed in rooms. Keep the room clean and switch off lights and fans when you leave.", "public"),
    ("Hostel fee information", "fees",
     "The hostel fee for Semester 5 must be paid by July 25, 2025. A late fee of Rs 500 is charged after the due date. "
     "Fees are paid at the hostel office.", "public"),
    ("Hostel facilities", "facilities",
     "Facilities include WiFi in all rooms, a common room, a study hall, a laundry area, a gym corner and 24 hour drinking water. "
     "Some rooms also have AC. Facility timings are put on the notice board.", "public"),
    ("Mess rules and timings", "mess",
     "Mess timings: breakfast 7:30 to 9:00 AM, lunch 12:30 to 2:00 PM, snacks 5:00 to 5:30 PM, dinner 7:30 to 9:00 PM. "
     "Send mess feedback to the mess committee. Food cannot be taken out of the dining hall.", "public"),
    ("How to raise a complaint", "complaints",
     "To raise a complaint, log in, open My Complaints and press New Complaint. Choose a category (Electrical, Plumbing, Cleaning, WiFi, "
     "Furniture, Security or Other), choose a priority and describe the problem. The status moves from Pending to In Progress to Resolved. "
     "The admin may add a reply. For emergencies such as fire or safety danger, also tell the warden's office immediately.", "public"),
    # ----- admin only -----
    ("Admin handbook: allocating rooms", "admin",
     "To allocate a room, open Students, press Edit on the student and choose a room. The system will not allow more students "
     "than the room capacity. Always check the room occupancy before promising a bed to a new student.", "admin"),
    ("Admin handbook: fee defaulters", "admin",
     "The accounts office prepares the confidential fee defaulter list after the due date. The warden must send a reminder "
     "before any action is taken. This list must not be shared with other students.", "admin"),
    ("Admin handbook: maintenance contacts", "admin",
     "Emergency plumber contact is 9000011111 and the electrician can be reached at maintenance@demo.com. "
     "Call the contractor only after the complaint is marked In Progress.", "admin"),
    ("Admin handbook: complaint escalation", "admin",
     "A High priority complaint that is still unresolved after 48 hours must be escalated to the chief warden. "
     "Write the reason for the delay in the admin reply.", "admin"),
]


def seed_all(db):
    # admin account
    admin = User(full_name="Admin", email=DEMO_ADMIN_EMAIL,
                 password_hash=hash_password(demo_admin_password()), role="admin")
    db.add(admin)

    # rooms
    for code, block, floor, capacity, facilities in ROOMS:
        room = Room(code=code, block=block, floor=floor, capacity=capacity)
        db.add(room)
        set_room_facilities(db, room, facilities)       # saved in the facilities + room_facilities tables
    db.flush()

    # students (this also creates their login accounts)
    students = []
    for name, email, course, year, contact, room, joined in STUDENTS:
        student = create_student_account(db, name, email, demo_student_password(), course, year,
                                         contact, room, join_date=when(joined))
        students.append(student)
    db.flush()

    # complaints
    for index, category, priority, status, text, response, created, resolved in COMPLAINTS:
        db.add(Complaint(student_id=students[index].id, category=category, priority=priority,
                         status=status, description=text, admin_response=response,
                         created_at=when(created), updated_at=when(created),
                         resolved_at=when(resolved) if resolved else None))

    # notices
    for title, body, pinned, audience, posted_by, created in NOTICES:
        db.add(Notice(title=title, body=body, pinned=pinned, audience=audience,
                      posted_by=posted_by, created_at=when(created)))

    # mess menu
    for day, meals in MESS.items():
        db.add(MessMenu(day=day, breakfast=meals[0], lunch=meals[1], snacks=meals[2], dinner=meals[3]))

    # assistant knowledge
    for title, category, content, level in KNOWLEDGE:
        db.add(KnowledgeDoc(title=title, category=category, content=content, access_level=level))

    db.commit()


def main():
    if settings.app_env == "production":
        print("Refusing to add demo data when APP_ENV=production.")
        sys.exit(1)

    if "--reset" in sys.argv:
        print("Deleting all tables and data...")
        drop_db_objects(engine)
        Base.metadata.drop_all(bind=engine)

    create_tables()
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            print("The database already has users. Use --reset to start again.")
            return
        seed_all(db)
        print("Demo data added.")
        print("  Admin  :", DEMO_ADMIN_EMAIL, "(password from DEMO_ADMIN_PASSWORD, default in README)")
        print("  Student:", STUDENTS[0][1], "(password from DEMO_STUDENT_PASSWORD, default in README)")
        print("  These passwords are for local testing only.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
