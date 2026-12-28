
import streamlit as st
from engine.pipeline import TextToSQLPipeline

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

# Initialize pipeline
if "pipeline" not in st.session_state:
    st.session_state.pipeline = TextToSQLPipeline()

if "pending_clarification" not in st.session_state:
    st.session_state.pending_clarification = False

if "clarification_question" not in st.session_state:
    st.session_state.clarification_question = ""

if "response" not in st.session_state:
    st.session_state.response = None


st.divider()

st.subheader("Ask Your Database")

# Main question input
if not st.session_state.pending_clarification:

    question = st.text_input(
        "Enter your question:",
        placeholder="Example: Show employees with salary"
    )

    if st.button("Generate SQL", type="primary"):

        if question.strip():

            response = st.session_state.pipeline.process_question(
                question
            )

            st.session_state.response = response

            if response["status"] == "clarification_required":

                st.session_state.pending_clarification = True
                st.session_state.clarification_question = response["question"]

            st.rerun()

        else:
            st.warning("Please enter a question.")


# Clarification section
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

            response = st.session_state.pipeline.process_clarification(
                answer
            )

            st.session_state.response = response
            st.session_state.pending_clarification = False
            st.session_state.clarification_question = ""

            st.rerun()

        else:
            st.warning("Please enter your answer.")


# Display results
response = st.session_state.response

if response:

    if response["status"] == "success":

        st.success("SQL query generated and executed successfully!")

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
