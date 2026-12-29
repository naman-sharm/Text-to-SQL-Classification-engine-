
import streamlit as st
import sqlite3
import pandas as pd

from engine.pipeline import TextToSQLPipeline
from utils.file_handler import FileHandler


st.set_page_config(
    page_title="Text-to-SQL Engine",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Text-to-SQL with Clarification Engine")

st.write(
    "Convert natural language questions into SQL queries "
    "and get database results instantly."
)


# ==========================================
# INITIALIZE SESSION STATE
# ==========================================

if "uploaded_database_path" not in st.session_state:
    st.session_state.uploaded_database_path = None

if "uploaded_tables" not in st.session_state:
    st.session_state.uploaded_tables = []

if "pipeline" not in st.session_state:
    st.session_state.pipeline = TextToSQLPipeline(
        db_path=st.session_state.uploaded_database_path
    )

if "pending_clarification" not in st.session_state:
    st.session_state.pending_clarification = False

if "clarification_question" not in st.session_state:
    st.session_state.clarification_question = ""

if "response" not in st.session_state:
    st.session_state.response = None


st.divider()


# ==========================================
# FILE UPLOAD SECTION
# ==========================================

st.subheader("📂 Upload Your Data")

st.write(
    "Upload your own CSV or Excel file to use your data."
)

uploaded_file = st.file_uploader(
    "Choose your data file",
    type=["csv", "xlsx"]
)

if st.button("Upload Data", type="primary"):

    if uploaded_file is not None:

        handler = FileHandler()

        result = handler.upload_file(uploaded_file)

        if result["success"]:

            st.session_state.uploaded_database_path = (
                result["database_path"]
            )

            st.session_state.uploaded_tables = (
                result["tables"]
            )

            # CONNECT UPLOADED DATABASE TO PIPELINE
            st.session_state.pipeline = TextToSQLPipeline(
                db_path=result["database_path"]
            )

            st.session_state.response = None
            st.session_state.pending_clarification = False
            st.session_state.clarification_question = ""

            st.success(result["message"])

            st.rerun()

        else:

            st.error(result["message"])

    else:

        st.warning("Please select a file first.")


# ==========================================
# DISPLAY UPLOADED DATABASE
# ==========================================

if st.session_state.uploaded_database_path:

    st.divider()

    st.subheader("📊 Uploaded Database")

    st.success("Your data has been uploaded successfully!")

    st.write("Detected Tables:")

    for table in st.session_state.uploaded_tables:

        st.write(f"✅ {table}")

    # PREVIEW UPLOADED DATA
    selected_table = st.selectbox(
        "Select table to preview",
        st.session_state.uploaded_tables
    )

    if selected_table:

        conn = sqlite3.connect(
            st.session_state.uploaded_database_path
        )

        try:

            preview = pd.read_sql_query(
                f'SELECT * FROM "{selected_table}" LIMIT 10',
                conn
            )

        finally:

            conn.close()

        st.subheader("Data Preview")

        st.dataframe(
            preview,
            use_container_width=True
        )


# ==========================================
# ASK YOUR DATABASE
# ==========================================

st.divider()

st.subheader("Ask Your Database")

if st.session_state.uploaded_database_path:

    st.info("Using your uploaded database.")

else:

    st.info("Using the default company database.")


# MAIN QUESTION INPUT
if not st.session_state.pending_clarification:

    question = st.text_input(
        "Enter your question:",
        placeholder="Example: Show employees with salary"
    )

    if st.button("Generate SQL", type="primary"):

        if question.strip():

            response = (
                st.session_state.pipeline.process_question(
                    question
                )
            )

            st.session_state.response = response

            if response["status"] == "clarification_required":

                st.session_state.pending_clarification = True

                st.session_state.clarification_question = (
                    response["question"]
                )

            st.rerun()

        else:

            st.warning("Please enter a question.")


# ==========================================
# CLARIFICATION SECTION
# ==========================================

if st.session_state.pending_clarification:

    st.warning(
        st.session_state.clarification_question
    )

    answer = st.text_input(
        "Your clarification answer:",
        key="clarification_answer"
    )

    if st.button("Submit Answer", type="primary"):

        if answer.strip():

            response = (
                st.session_state.pipeline.process_clarification(
                    answer
                )
            )

            st.session_state.response = response

            st.session_state.pending_clarification = False

            st.session_state.clarification_question = ""

            st.rerun()

        else:

            st.warning("Please enter your answer.")


# ==========================================
# DISPLAY QUERY RESULTS
# ==========================================

response = st.session_state.response

if response:

    if response["status"] == "success":

        st.success(
            "SQL query generated and executed successfully!"
        )

        st.subheader("Generated SQL")

        st.code(
            response["sql_query"],
            language="sql"
        )

        st.subheader("Query Results")

        st.dataframe(
            response["result"],
            use_container_width=True
        )

        st.write(
            f"Total records found: {len(response['result'])}"
        )

    elif response["status"] == "error":

        st.error(response["message"])
