import sqlite3

DB = "kyc.db"

def get_db():
    return sqlite3.connect(DB, check_same_thread=False)

def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        username TEXT UNIQUE,
        email TEXT UNIQUE,
        password TEXT
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS documents (
        user_id TEXT,
        doc_type TEXT,
        file_name TEXT,
        status TEXT,
        extracted_name TEXT,
        extracted_id TEXT,
        UNIQUE(user_id, doc_type)
    )""")

    conn.commit()
