import sqlite3
import threading

DATABASE_PATH = "data/usergroups.db"

_db_lock = threading.Lock()

def init_db() -> tuple:
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    with _db_lock, conn:
        # Create table if it doesn't exist
        conn.execute(
            "CREATE TABLE IF NOT EXISTS usergroups (group_id TEXT PRIMARY KEY)"
        )

    cursor = conn.execute("SELECT group_id FROM usergroups")
    existing_ids = {row[0] for row in cursor.fetchall()}

    return conn, existing_ids

def add_usergroup(conn: sqlite3.Connection, cached_ids: set[str], group_id: str) -> bool:
    with _db_lock:
        if group_id in cached_ids:
            return True

        with conn:
            conn.execute(
                "INSERT OR IGNORE INTO usergroups (group_id) VALUES (?)",
                (group_id,)
            )

        # Since the loaded DB is static and won't update, we need to directly add the usergroup to our cached ids
        cached_ids.add(group_id)
        
        return True

def remove_usergroup(conn: sqlite3.Connection, cached_ids: set[str], group_id: str) -> bool:
    with _db_lock:
        if group_id not in cached_ids:
            return True

        with conn:
            conn.execute(
                "DELETE FROM usergroups WHERE group_id = ?",
                (group_id,)
            )

        # Same thing as with add_usergroup
        cached_ids.discard(group_id)

        # At the time of writing I've realized that this is actually just stupid returning a boolean but ok
        return True
    


    