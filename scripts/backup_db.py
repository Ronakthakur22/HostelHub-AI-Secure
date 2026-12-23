# ================================================
# backup_db.py - backup and restore for the SQLite database
#
#   python scripts/backup_db.py                      makes backups/hostelhub_YYYYMMDD_HHMMSS.db
#   python scripts/backup_db.py --restore FILE.db    puts a backup back (STOP the server first!)
#
# It uses SQLite's own backup feature, so the copy is consistent even if the
# app is running while you back up. (For PostgreSQL use the pg_dump tool.)
# ================================================

import os
import sqlite3
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def sqlite_path_from_url(url):
    # "sqlite:///./hostelhub.db" -> "<project>/hostelhub.db"
    if not url.startswith("sqlite:///"):
        raise ValueError("This script only works with SQLite. For PostgreSQL use pg_dump.")
    path = url.replace("sqlite:///", "", 1)
    if not os.path.isabs(path):
        path = os.path.join(os.getcwd(), path)
    return os.path.normpath(path)


def copy_database(source_path, target_path):
    # SQLite online backup: copies page by page, safe while the database is in use
    source = sqlite3.connect(source_path)
    target = sqlite3.connect(target_path)
    try:
        source.backup(target)
    finally:
        target.close()
        source.close()


def make_backup(db_path, backup_folder):
    os.makedirs(backup_folder, exist_ok=True)
    name = "hostelhub_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".db"
    target = os.path.join(backup_folder, name)
    copy_database(db_path, target)
    return target


def restore_backup(backup_path, db_path):
    if not os.path.exists(backup_path):
        raise FileNotFoundError("Backup file not found: " + backup_path)
    copy_database(backup_path, db_path)


def main():
    from app.config import settings
    db_path = sqlite_path_from_url(settings.database_url)

    if "--restore" in sys.argv:
        backup_path = sys.argv[sys.argv.index("--restore") + 1]
        restore_backup(backup_path, db_path)
        print("Restored", backup_path, "->", db_path)
    else:
        target = make_backup(db_path, os.path.join(ROOT, "backups"))
        print("Backup saved:", target)


if __name__ == "__main__":
    main()
