
from engine.nlu_engine import NLUEngine
from engine.clarification_engine import ClarificationEngine
from engine.sql_engine import SQLEngine
from engine.execution_engine import ExecutionEngine
from engine.schema_engine import SchemaEngine


class TextToSQLPipeline:

    def __init__(self, db_path=None):

        # STEP 1: Database connection
        self.execution = ExecutionEngine(db_path)

        # STEP 2: Detect dynamic database schema
        self.schema_engine = SchemaEngine(db_path)
        self.schema = self.schema_engine.extract_schema()

        # STEP 3: Initialize NLU with dynamic schema
        self.nlu = NLUEngine(self.schema)

        # STEP 4: Initialize clarification engine
        self.clarification = ClarificationEngine(self.schema)

        # STEP 5: Initialize SQL engine with schema
        self.sql_engine = SQLEngine(self.schema)

    # STEP 1: PROCESS USER QUESTION
    def process_question(self, question):

        nlu_result = self.nlu.process_query(question)

        clarification_result = self.clarification.analyze(
            nlu_result
        )

        if clarification_result["needs_clarification"]:

            return {
                "status": "clarification_required",
                "question": clarification_result["question"],
                "reason": clarification_result["reason"]
            }

        return self.generate_and_execute(nlu_result)

    # STEP 2: PROCESS CLARIFICATION ANSWER
    def process_clarification(self, answer):

        clarification_result = self.clarification.process_answer(
            answer
        )

        if not clarification_result["success"]:

            return {
                "status": "error",
                "message": clarification_result["message"]
            }

        resolved_query = clarification_result["resolved_query"]

        return self.generate_and_execute(resolved_query)

    # STEP 3: GENERATE SQL AND EXECUTE
    def generate_and_execute(self, nlu_result):

        sql_query = self.sql_engine.generate_sql(nlu_result)

        if sql_query is None:

            return {
                "status": "error",
                "message": "Unable to generate SQL query."
            }

        result = self.execution.execute_query(sql_query)

        if result is None:

            return {
                "status": "error",
                "message": "SQL execution failed."
            }

        return {
            "status": "success",
            "original_question": nlu_result["original_question"],
            "sql_query": sql_query,
            "result": result
        }


# TESTING
if __name__ == "__main__":

    pipeline = TextToSQLPipeline()

    print("\n" + "=" * 60)
    print("TEXT TO SQL - INTERACTIVE PIPELINE")
    print("=" * 60)

    print("\nDETECTED DATABASE SCHEMA:")
    print(pipeline.schema)

    question = "Show me employees with salary"

    print("\nUSER QUESTION:", question)

    response = pipeline.process_question(question)

    print("\nPIPELINE STATUS:", response["status"])

    if response["status"] == "clarification_required":

        print("\nSYSTEM:", response["question"])

        answer = "Above 40000"

        print("\nUSER ANSWER:", answer)

        response = pipeline.process_clarification(answer)

    if response["status"] == "success":

        print("\nGENERATED SQL:")
        print(response["sql_query"])

        print("\nQUERY RESULT:")
        print(response["result"])

    else:

        print("\nERROR:")
        print(response["message"])
