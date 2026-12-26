
import streamlit as st

st.set_page_config(
    page_title="Text-to-SQL Engine",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Text-to-SQL with Clarification Engine")

st.write(
    "Convert natural language questions into SQL queries "
    "with intelligent clarification."
)

st.info("Project setup successful!")

question = st.text_area(
    "Enter your question:",
    placeholder="Example: Show me all employees with salary above 30000"
)

if st.button("Generate SQL"):
    if question.strip():
        st.write("Your question:", question)
        st.warning(
            "SQL generation module will be developed in upcoming steps."
        )
    else:
        st.error("Please enter a question.")
