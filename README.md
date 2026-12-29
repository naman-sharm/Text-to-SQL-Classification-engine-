# 🧠 Text-to-SQL with Clarification Engine

**Convert Natural Language into SQL Queries — No SQL Knowledge Required!**

Text-to-SQL with Clarification Engine is a Python-based application that allows users to interact with databases using simple English questions. It automatically detects database tables and columns, understands user queries, generates SQL statements, and displays the results.

The system also includes a clarification mechanism that asks follow-up questions whenever a user's query is incomplete or requires additional information.

## 🚀 Key Features

- **Natural Language to SQL:** Convert plain English questions into SQL queries.
- **Dynamic Schema Detection:** Automatically detects database tables and columns.
- **CSV & Excel Upload:** Upload your own CSV or XLSX datasets.
- **Dynamic Column Matching:** Identifies relevant columns from user questions.
- **Smart Filtering:** Supports numeric and categorical conditions.
- **Multiple Conditions:** Supports AND and OR operators.
- **Nested Conditions:** Supports conditions using parentheses.
- **Sorting:** Sort results in ascending and descending order.
- **Aggregations:** Supports COUNT, SUM, AVG, MIN and MAX.
- **Clarification Engine:** Asks follow-up questions when additional information is needed.
- **SQL Execution:** Executes generated SQL queries using SQLite.
- **Data Preview:** Preview uploaded datasets directly in the application.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Web application interface |
| SQLite | Database management |
| Pandas | Data processing |
| SQL | Query generation and execution |

<h2 align="center">🎬 Project Demo</h2>

<p align="center">
  <img src="Text to Sql 3.gif " width="850" alt="Text-to-SQL Project Demo">
</p>




## 📂 Project Structure

```text
Text-to-SQL-Clarification-Engine/
│
├── database/
│   ├── db.py
│   └── setup_db.py
│
├── engine/
│   ├── schema_engine.py
│   ├── nlu_engine.py
│   ├── clarification_engine.py
│   ├── sql_engine.py
│   ├── execution_engine.py
│   └── pipeline.py
│
├── utils/
│   └── file_handler.py
│
├── data/
│   └── company.db
│
├── uploads/
│
├── app.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/Text-to-SQL-Clarification-Engine.git
```

### 2. Navigate to Project Directory

```bash
cd Text-to-SQL-Clarification-Engine
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

`http://localhost:8501`

## 💡 Example Queries

You can ask questions in natural language, such as:

### Basic Queries

```text
Show all employees
Show all cell phones
Show records where price is greater than 20000
```

### Filtering

```text
Show cell phones where price is greater than 20000
Show employees where age is greater than 25
Show records where city is Jaipur
```

### Multiple Conditions

```text
Show records where price is greater than 20000 AND brand is Samsung
```

```text
Show records where price is greater than 20000 OR brand is Apple
```

### Sorting

```text
Show cell phones sorted by price in ascending order
Show cell phones sorted by price in descending order
```

### Aggregate Queries

```text
Count all employees
Find the maximum price
Find the minimum price
Calculate the average price
Calculate the total salary
```

*Note: Queries must use columns and values available in the selected dataset.*

## 🔄 How It Works

1. User uploads a CSV or Excel dataset.
2. The application converts the uploaded data into an SQLite database.
3. The Schema Engine detects available tables and columns.
4. The NLU Engine analyzes the natural language question.
5. The Clarification Engine identifies missing information and asks follow-up questions when required.
6. The SQL Engine generates the SQL query.
7. The Execution Engine executes the query.
8. Results are displayed in the Streamlit interface.

## 📸 Application Workflow

1. Upload your dataset.
2. Select a table and preview its data.
3. Enter a question in natural language.
4. Answer any clarification question if requested.
5. View the generated SQL query.
6. Explore the query results.

## 🎯 Project Objective

The main objective of this project is to make database interaction easier and more accessible by reducing the need to manually write SQL queries.

It aims to provide a dynamic Text-to-SQL solution that can work with different datasets instead of depending on a fixed database schema.

## 🔮 Future Improvements

- Integration with advanced Large Language Models (LLMs).
- Support for more database systems such as MySQL and PostgreSQL.
- Improved natural language understanding.
- Support for complex SQL queries and joins.
- Query history and downloadable results.
- Enhanced clarification and error-handling capabilities.

## 👨‍💻 Author

**Naman Sharma**

Aspiring Data Scientist | Python | SQL | Machine Learning | Data Analytics

---

⭐ If you find this project useful, consider giving it a star!
