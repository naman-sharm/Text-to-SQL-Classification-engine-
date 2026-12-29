
import sqlite3
import os


class SchemaEngine:

    def __init__(self, db_path=None):

        BASE_DIR = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        if db_path is None:
            db_path = os.path.join(
                BASE_DIR, "data", "company.db"
            )

        self.db_path = db_path
        self.schema = {}

    def get_tables(self):

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
        """)

        tables = [row[0] for row in cursor.fetchall()]

        conn.close()

        return tables

    def get_columns(self, table_name):

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            f'PRAGMA table_info("{table_name}")'
        )

        columns = cursor.fetchall()

        conn.close()

        column_details = []

        for col in columns:

            column_details.append({
                "column": col[1],
                "type": col[2],
                "primary_key": bool(col[5]),
                "not_null": bool(col[3])
            })

        return column_details

    def extract_schema(self):

        tables = self.get_tables()

        self.schema = {}

        for table in tables:

            self.schema[table] = self.get_columns(table)

        return self.schema

    def get_schema_context(self):

        schema = self.extract_schema()

        context = "DATABASE SCHEMA INFORMATION:\n\n"

        for table, columns in schema.items():

            context += f"TABLE: {table}\n"

            for col in columns:

                context += (
                    f"- {col['column']} ({col['type']})"
                )

                if col["primary_key"]:
                    context += " [PRIMARY KEY]"

                if col["not_null"]:
                    context += " [NOT NULL]"

                context += "\n"

            context += "\n"

        return context


if __name__ == "__main__":

    engine = SchemaEngine()

    print("DETECTED TABLES:")
    print(engine.get_tables())

    print("\nSCHEMA:")
    print(engine.extract_schema())

    print("\nSCHEMA CONTEXT:")
    print(engine.get_schema_context())
