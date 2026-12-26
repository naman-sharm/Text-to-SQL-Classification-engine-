
import sqlite3

DB_PATH = "data/company.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def get_schema():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
    """)

    tables = cursor.fetchall()

    schema = {}

    for table in tables:
        table_name = table[0]

        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()

        schema[table_name] = [
            {
                "column": col[1],
                "type": col[2],
                "primary_key": bool(col[5])
            }
            for col in columns
        ]

    conn.close()

    return schema
