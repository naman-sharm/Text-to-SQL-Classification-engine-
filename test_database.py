
from database.db import get_connection, get_schema

# Test database connection
conn = get_connection()
cursor = conn.cursor()

cursor.execute("SELECT * FROM employees")
records = cursor.fetchall()

print("Total Employees:", len(records))

print("\nEmployee Records:")
for record in records:
    print(record)

conn.close()

# Extract database schema
print("\nDatabase Schema:")
schema = get_schema()

for table, columns in schema.items():
    print(f"\nTable: {table}")
    for column in columns:
        print(column)
