# ================================================
# database.py - connects Python to the database
# ================================================

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

# SQLite needs this extra option when used with FastAPI
connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(settings.database_url, connect_args=connect_args)

# SQLite does not check foreign keys unless we ask it to
if settings.database_url.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def turn_on_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# every model (table) class inherits from Base
Base = declarative_base()


def get_db():
    # FastAPI gives every request its own database session
    # and closes it when the request is finished
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    # importing models makes sure all tables are registered in Base
    from app import models  # noqa: F401
    from app.db_extras import install_db_objects
    from sqlalchemy import inspect

    Base.metadata.create_all(bind=engine)
    install_db_objects(engine)         # views + triggers (safe to run again and again)

    # an old database (made before facilities got their own table) must be reset once
    old_columns = [c["name"] for c in inspect(engine).get_columns("rooms")]
    if "facilities" in old_columns:
        print("WARNING: this database was created by an older version of HostelHub.")
        print("         Run:  python scripts/seed_demo_data.py --reset")
