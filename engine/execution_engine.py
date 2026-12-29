
import sqlite3
import os
import pandas as pd


class ExecutionEngine:

    def __init__(self, db_path=None):

        BASE_DIR = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        if db_path is None:
            db_path = os.path.join(
                BASE_DIR, "data", "company.db"
            )

        self.db_path = db_path

    def execute_query(self, sql_query):

        if not sql_query:
            return None

        if not os.path.exists(self.db_path):
            print("Database file not found:", self.db_path)
            return None

        conn = sqlite3.connect(self.db_path)

        try:

            result = pd.read_sql_query(
                sql_query,
                conn
            )

            return result

        except Exception as e:

            print("SQL Execution Error:", e)
            return None

        finally:

            conn.close()


if __name__ == "__main__":

    engine = ExecutionEngine()

    query = "SELECT * FROM employees LIMIT 5;"

    print("EXECUTING SQL:")
    print(query)

    result = engine.execute_query(query)

    print("\nQUERY RESULT:")
    print(result)
