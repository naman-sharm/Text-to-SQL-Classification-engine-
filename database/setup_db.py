\
import sqlite3
import os

# Get project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Create data folder if it does not exist
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Database path
DB_PATH = os.path.join(DATA_DIR, "company.db")

# Connect to database
conn = sqlite3.connect(DB_PATH)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department TEXT,
    salary REAL,
    age INTEGER,
    city TEXT,
    joining_date TEXT
)
""")

employees = [
    (1, "Rahul Sharma", "IT", 45000, 25, "Jaipur", "2023-01-15"),
    (2, "Priya Verma", "HR", 35000, 27, "Delhi", "2022-05-20"),
    (3, "Amit Kumar", "Finance", 55000, 30, "Mumbai", "2021-08-10"),
    (4, "Neha Singh", "IT", 60000, 28, "Jaipur", "2020-11-12"),
    (5, "Rohit Mehta", "Marketing", 40000, 26, "Alwar", "2023-03-05"),
    (6, "Anjali Gupta", "HR", 38000, 24, "Delhi", "2024-01-10"),
    (7, "Vikas Yadav", "IT", 75000, 32, "Bangalore", "2019-06-18"),
    (8, "Sneha Jain", "Finance", 50000, 29, "Jaipur", "2022-09-25"),
    (9, "Karan Patel", "Marketing", 42000, 27, "Mumbai", "2021-12-01"),
    (10, "Pooja Agarwal", "IT", 65000, 31, "Alwar", "2020-04-15")
]

cursor.executemany("""
INSERT OR IGNORE INTO employees
(employee_id, name, department, salary, age, city, joining_date)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", employees)

conn.commit()
conn.close()

print("Database created successfully!")
print("Employee records inserted successfully!")
print("Database location:", DB_PATH)
