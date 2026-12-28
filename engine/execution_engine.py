
import sqlite3
import os
import pandas as pd


class ExecutionEngine:

    def __init__(self):

        BASE_DIR = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        self.db_path = os.path.join(
            BASE_DIR, "data", "company.db"
        )

    def execute_query(self, sql_query):

        if not sql_query:
            return None

        conn = sqlite3.connect(self.db_path)

        try:
            result = pd.read_sql_query(sql_query, conn)
            return result

        except Exception as e:
            print("SQL Execution Error:", e)
            return None

        finally:
            conn.close()


if __name__ == "__main__":

    engine = ExecutionEngine()

    query = "SELECT * FROM employees WHERE city = 'Jaipur';"

    print("EXECUTING SQL:")
    print(query)

    result = engine.execute_query(query)

    print("\nQUERY RESULT:")
    print(result)
