
from database.db import get_connection


class SchemaEngine:

    def __init__(self):
        self.schema = {}

    # 1. Detect all database tables
    def get_tables(self):

        conn = get_connection()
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

    # 2. Extract table columns
    def get_columns(self, table_name):

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(f"PRAGMA table_info('{table_name}')")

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

    # 3. Extract complete database schema
    def extract_schema(self):

        tables = self.get_tables()

        self.schema = {}

        for table in tables:

            self.schema[table] = self.get_columns(table)

        return self.schema

    # 4. Convert schema into AI-friendly text
    def get_schema_context(self):

        schema = self.extract_schema()

        context = "DATABASE SCHEMA INFORMATION:\n\n"

        for table, columns in schema.items():

            context += f"TABLE: {table}\n"

            for col in columns:

                context += (
                    f"- {col['column']} "
                    f"({col['type']})"
                )

                if col["primary_key"]:
                    context += " [PRIMARY KEY]"

                if col["not_null"]:
                    context += " [NOT NULL]"

                context += "\n"

            context += "\n"

        return context


# Quick testing
if __name__ == "__main__":

    engine = SchemaEngine()

    print("\nDETECTED TABLES:")
    print(engine.get_tables())

    print("\nEXTRACTED SCHEMA:")
    print(engine.extract_schema())

    print("\nAI FRIENDLY SCHEMA CONTEXT:")
    print(engine.get_schema_context())
