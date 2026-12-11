import sqlite3

DATABASE_PATH = "data/usergroups.db"

def init_db() -> tuple:
    conn = sqlite3.connect(DATABASE_PATH)
    with conn:
        # Create table if it doesn't exist
        conn.execute(
            "CREATE TABLE IF NOT EXISTS usergroups (group_id TEXT PRIMARY KEY)"
        )

    cursor = conn.execute("SELECT group_id FROM usergroups")
    existing_ids = {row[0] for row in cursor.fetchall()}

    return conn, existing_ids

def add_usergroup(conn: sqlite3.Connection, cached_ids: set[str], group_id: str) -> bool:
    if group_id in cached_ids:
        return False

    with conn:
        conn.execute(
            "INSERT OR IGNORE INTO usergroups (group_id) VALUES (?)",
            (group_id,)
        )

    # Since the loaded DB is static and won't update, we need to directly add the usergroup to our cached ids
    cached_ids.add(group_id)
    
    return True

    


    