
import streamlit as st
import sqlite3
import pandas as pd

from engine.pipeline import TextToSQLPipeline
from utils.file_handler import FileHandler


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Text-to-SQL Engine",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Main application */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Header */
.main-header {
    padding: 25px 28px;
    border-radius: 14px;
    background: linear-gradient(120deg, #14213d, #263f68);
    color: white;
    margin-bottom: 25px;
}

.main-header h1 {
    color: white;
    font-size: 30px;
    margin-bottom: 8px;
}

.main-header p {
    color: #d8e3f3;
    font-size: 15px;
    margin-bottom: 0;
}

/* Section headings */
.section-heading {
    font-size: 21px;
    font-weight: 650;
    margin-top: 12px;
    margin-bottom: 5px;
}

/* Small description */
.section-description {
    color: #8b95a5;
    font-size: 14px;
    margin-bottom: 18px;
}

/* Cards */
div[data-testid="stMetric"] {
    background: rgba(128, 128, 128, 0.07);
    padding: 15px;
    border-radius: 10px;
    border: 1px solid rgba(128, 128, 128, 0.15);
}

/* Buttons */
.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    min-height: 42px;
}

/* Dataframes */
div[data-testid="stDataFrame"] {
    border-radius: 10px;
    overflow: hidden;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    border-right: 1px solid rgba(128, 128, 128, 0.15);
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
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


# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="main-header">
    <h1>🧠 Text-to-SQL Engine</h1>
    <p>
        Ask questions in natural language, generate SQL automatically,
        and explore your database without writing SQL manually.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🧠 SQL Assistant")

    st.caption("Your intelligent database assistant")

    st.divider()

    st.subheader("📂 Upload Dataset")

    st.write(
        "Upload a CSV or Excel file to start querying your own data."
    )

    uploaded_file = st.file_uploader(
        "Choose your dataset",
        type=["csv", "xlsx"],
        help="Supported formats: CSV and Excel (.xlsx)"
    )

    if st.button(
        "⬆️ Upload Dataset",
        type="primary",
        use_container_width=True
    ):

        if uploaded_file is not None:

            with st.spinner("Uploading and processing your dataset..."):

                handler = FileHandler()
                result = handler.upload_file(uploaded_file)

            if result["success"]:

                st.session_state.uploaded_database_path = (
                    result["database_path"]
                )

                st.session_state.uploaded_tables = (
                    result["tables"]
                )

                # Initialize pipeline with uploaded database
                st.session_state.pipeline = TextToSQLPipeline(
                    db_path=result["database_path"]
                )

                # Reset previous query and clarification
                st.session_state.response = None
                st.session_state.pending_clarification = False
                st.session_state.clarification_question = ""

                st.success(result["message"])
                st.rerun()

            else:
                st.error(result["message"])

        else:
            st.warning("Please select a CSV or Excel file first.")

    st.divider()

    st.subheader("📊 Database Status")

    if st.session_state.uploaded_database_path:

        st.success("Custom dataset connected")

        st.caption("Tables detected")

        for table in st.session_state.uploaded_tables:
            st.write(f"📄 {table}")

    else:

        st.info("Default company database connected")

    st.divider()

    st.caption("Text-to-SQL with Clarification Engine")
    st.caption("Built using Python, Streamlit and SQLite")


# ==========================================
# DATABASE OVERVIEW
# ==========================================

st.markdown(
    '<div class="section-heading">📊 Database Overview</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'View your connected database and explore the uploaded data.'
    '</div>',
    unsafe_allow_html=True
)

if st.session_state.uploaded_database_path:

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Database",
        "Uploaded Dataset"
    )

    col2.metric(
        "Tables Detected",
        len(st.session_state.uploaded_tables)
    )

    col3.metric(
        "Status",
        "Connected"
    )

    if st.session_state.uploaded_tables:

        with st.expander("🔍 Explore Dataset Preview", expanded=True):

            selected_table = st.selectbox(
                "Select a table",
                st.session_state.uploaded_tables,
                key="preview_table"
            )

            if selected_table:

                conn = sqlite3.connect(
                    st.session_state.uploaded_database_path
                )

                try:

                    # Safely quote table identifier
                    safe_table = selected_table.replace('"', '""')

                    preview = pd.read_sql_query(
                        f'SELECT * FROM "{safe_table}" LIMIT 10',
                        conn
                    )

                finally:
                    conn.close()

                preview_col1, preview_col2 = st.columns(2)

                preview_col1.metric(
                    "Columns",
                    len(preview.columns)
                )

                preview_col2.metric(
                    "Preview Rows",
                    len(preview)
                )

                st.dataframe(
                    preview,
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Showing the first 10 rows of the selected table."
                )

else:

    col1, col2, col3 = st.columns(3)

    col1.metric("Database", "Company DB")
    col2.metric("Dataset", "Default")
    col3.metric("Status", "Connected")

    st.info(
        "Upload your CSV or Excel dataset from the sidebar "
        "to query your own data."
    )


st.divider()


# ==========================================
# ASK YOUR DATABASE
# ==========================================

st.markdown(
    '<div class="section-heading">💬 Ask Your Database</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Write your question in simple English. The engine will generate '
    'and execute the SQL query automatically.'
    '</div>',
    unsafe_allow_html=True
)

if st.session_state.uploaded_database_path:
    st.success("🟢 Querying your uploaded dataset")
else:
    st.info("🔵 Querying the default company database")


# ==========================================
# QUESTION INPUT
# ==========================================

if not st.session_state.pending_clarification:

    with st.form("question_form"):

        question = st.text_input(
            "Enter your question",
            placeholder="Example: Show cell phones where price is greater than 20000",
            help="Ask questions about your connected database."
        )

        submit_question = st.form_submit_button(
            "🚀 Generate SQL",
            type="primary",
            use_container_width=True
        )

    if submit_question:

        if question.strip():

            with st.spinner("Understanding your question and generating SQL..."):

                response = (
                    st.session_state.pipeline.process_question(
                        question.strip()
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
            st.warning("Please enter a question first.")


# ==========================================
# CLARIFICATION SECTION
# ==========================================

if st.session_state.pending_clarification:

    st.divider()

    st.subheader("❓ Clarification Required")

    st.info(
        "The engine needs a little more information "
        "to understand your question correctly."
    )

    st.warning(
        st.session_state.clarification_question
    )

    with st.form("clarification_form"):

        answer = st.text_input(
            "Your answer",
            placeholder="Enter your clarification here",
            key="clarification_answer"
        )

        submit_answer = st.form_submit_button(
            "Submit Answer",
            type="primary",
            use_container_width=True
        )

    if submit_answer:

        if answer.strip():

            with st.spinner("Processing your answer..."):

                response = (
                    st.session_state.pipeline.process_clarification(
                        answer.strip()
                    )
                )

            st.session_state.response = response

            if response["status"] == "clarification_required":

                st.session_state.pending_clarification = True

                st.session_state.clarification_question = (
                    response["question"]
                )

            else:

                st.session_state.pending_clarification = False
                st.session_state.clarification_question = ""

            st.rerun()

        else:
            st.warning("Please enter your answer.")


# ==========================================
# QUERY RESULTS
# ==========================================

response = st.session_state.response

if response:

    st.divider()

    if response["status"] == "success":

        st.success(
            "✅ SQL query generated and executed successfully!"
        )

        # Generated SQL
        st.subheader("⚡ Generated SQL")

        st.code(
            response["sql_query"],
            language="sql",
            line_numbers=True
        )

        # Results
        st.subheader("📋 Query Results")

        result_data = response["result"]

        if result_data is not None:

            total_records = len(result_data)

            result_col1, result_col2 = st.columns(2)

            result_col1.metric(
                "Total Records Found",
                total_records
            )

            if isinstance(result_data, pd.DataFrame):

                result_col2.metric(
                    "Columns Returned",
                    len(result_data.columns)
                )

                st.dataframe(
                    result_data,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.dataframe(
                    result_data,
                    use_container_width=True,
                    hide_index=True
                )

            if total_records == 0:

                st.info(
                    "The query executed successfully, but no records matched your conditions."
                )

        else:

            st.info("The query executed successfully. No result data returned.")

    elif response["status"] == "error":

        st.error(
            f"❌ {response.get('message', 'Something went wrong.')}"
        )

    elif response["status"] == "clarification_required":

        st.info(
            "Please provide the clarification requested above."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Text-to-SQL with Clarification Engine | "
    "Python • Streamlit • SQLite"
)
