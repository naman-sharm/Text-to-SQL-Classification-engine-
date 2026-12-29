
import re


class ClarificationEngine:

    def __init__(self, schema=None):
        self.schema = schema or {}
        self.pending_query = None
        self.pending_column = None

    # Get column information dynamically
    def get_column_info(self, column_name):

        for table_name, columns in self.schema.items():

            for column in columns:

                if column["column"].lower() == str(column_name).lower():
                    return column

        return None

    # Analyze user query
    def analyze(self, nlu_result):

        question = nlu_result["original_question"].lower()
        intent = nlu_result["intent"]
        entities = nlu_result["entities"]

        clarification = None
        reason = None
        pending_column = None

        # Unknown intent
        if intent == "UNKNOWN":

            reason = "Unknown user intent"
            clarification = (
                "What would you like to do? "
                "Please specify whether you want to show, count, "
                "or analyze your data."
            )

        # Missing aggregate column
        elif intent in ["MAX", "MIN", "AVERAGE", "SUM"]:

            if not entities.get("metric"):

                available_columns = entities.get("matched_columns", [])

                reason = "Missing aggregate metric"

                if available_columns:
                    clarification = (
                        "Which column would you like to analyze? "
                        + ", ".join(available_columns)
                    )
                else:
                    clarification = (
                        "Which column would you like to analyze?"
                    )

        # Missing filter condition
        elif intent == "SELECT":

            matched_columns = entities.get("matched_columns", [])
            existing_filters = entities.get("filters", [])

            for column_name in matched_columns:

                column_info = self.get_column_info(column_name)

                if not column_info:
                    continue

                data_type = str(column_info.get("type", "")).upper()

                is_numeric = any(
                    dtype in data_type
                    for dtype in ["INT", "REAL", "FLOAT", "DOUBLE", "NUMERIC", "DECIMAL"]
                )

                # Ask condition only for numeric columns
                if is_numeric:

                    already_filtered = any(
                        str(item.get("column", "")).lower()
                        == column_name.lower()
                        for item in existing_filters
                    )

                    if not already_filtered:

                        if re.search(
                            r"\b(with|where|having)\b",
                            question
                        ):

                            pending_column = column_name
                            reason = "Filter condition is incomplete"

                            clarification = (
                                f"What condition should I apply to "
                                f"{column_name}? For example, above 40000."
                            )

                            break

        result = {
            "needs_clarification": clarification is not None,
            "reason": reason,
            "question": clarification
        }

        if clarification:

            self.pending_query = nlu_result
            self.pending_column = pending_column

        else:

            self.pending_query = None
            self.pending_column = None

        return result

    # Process clarification answer
    def process_answer(self, answer):

        if self.pending_query is None:

            return {
                "success": False,
                "message": "No pending clarification found."
            }

        answer = answer.strip()

        if not answer:

            return {
                "success": False,
                "message": "Please provide a valid answer."
            }

        result = self.pending_query
        entities = result["entities"]

        # Handle missing aggregate metric
        if result["intent"] in ["MAX", "MIN", "AVERAGE", "SUM"]:

            matched_columns = entities.get("matched_columns", [])

            selected_column = next(
                (
                    col for col in matched_columns
                    if col.lower() == answer.lower()
                ),
                None
            )

            if not selected_column:

                return {
                    "success": False,
                    "message": (
                        "Please enter one of these columns: "
                        + ", ".join(matched_columns)
                    )
                }

            entities["metric"] = selected_column

        # Handle generic filter clarification
        elif self.pending_column:

            column_name = self.pending_column

            match = re.search(
                r"(greater than|more than|less than|equal to|"
                r"above|below|over|under|at least|at most|"
                r">=|<=|!=|>|<|=)?\s*₹?\s*(-?\d+(?:\.\d+)?)",
                answer.lower()
            )

            if not match:

                return {
                    "success": False,
                    "message": (
                        "Please provide a valid condition, "
                        "such as above 40000 or below 20000."
                    )
                }

            operator_text = match.group(1) or "above"

            operator_map = {
                "above": ">",
                "over": ">",
                "greater than": ">",
                "more than": ">",
                "below": "<",
                "under": "<",
                "less than": "<",
                "equal to": "=",
                "at least": ">=",
                "at most": "<=",
                ">=": ">=",
                "<=": "<=",
                "!=": "!=",
                ">": ">",
                "<": "<",
                "=": "="
            }

            operator = operator_map[operator_text]

            value = float(match.group(2))

            entities.setdefault("filters", []).append({
                "column": column_name,
                "operator": operator,
                "value": value
            })

            # Backward compatibility
            if column_name.lower() == "salary":

                entities["salary_condition"] = {
                    "operator": operator,
                    "value": value
                }

            elif column_name.lower() == "age":

                entities["age_condition"] = {
                    "operator": operator,
                    "value": value
                }

        else:

            return {
                "success": False,
                "message": "Unable to understand the clarification answer."
            }

        result["clarification_answer"] = answer

        result["ambiguity"] = {
            "is_ambiguous": False,
            "reason": None,
            "clarification": None
        }

        self.pending_query = None
        self.pending_column = None

        return {
            "success": True,
            "message": "Clarification resolved successfully.",
            "resolved_query": result
        }


if __name__ == "__main__":

    from engine.schema_engine import SchemaEngine
    from engine.nlu_engine import NLUEngine

    schema = SchemaEngine().extract_schema()

    nlu = NLUEngine(schema)
    clarification_engine = ClarificationEngine(schema)

    question = "Show me employees with salary"

    nlu_result = nlu.process_query(question)

    clarification = clarification_engine.analyze(nlu_result)

    print("CLARIFICATION:", clarification)

    if clarification["needs_clarification"]:

        answer = "Above 40000"

        print("USER ANSWER:", answer)

        result = clarification_engine.process_answer(answer)

        print("RESOLVED RESULT:", result)
