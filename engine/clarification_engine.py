
class ClarificationEngine:

    def __init__(self):
        self.pending_query = None

    # 1. Analyze query for missing information
    def analyze(self, nlu_result):

        question = nlu_result["original_question"].lower()
        intent = nlu_result["intent"]
        entities = nlu_result["entities"]

        clarification = None
        reason = None

        # Unknown intent
        if intent == "UNKNOWN":
            reason = "Unknown user intent"
            clarification = (
                "What would you like to do? "
                "Show employees, count employees, "
                "or analyze salary or age?"
            )

        # Missing aggregate metric
        elif intent in ["MAX", "MIN", "AVERAGE", "SUM"]:
            if entities["metric"] is None:
                reason = "Missing aggregate metric"
                clarification = (
                    "Which field would you like to analyze: salary or age?"
                )

        # Salary condition is incomplete
        elif "salary" in question or "salaries" in question:
            if entities["salary_condition"] is None:
                if any(word in question for word in [
                    "above", "below", "greater than",
                    "less than", "over", "under",
                    "equal to", "more than"
                ]):
                    reason = "Salary amount is missing"
                    clarification = (
                        "What salary amount should I use?"
                    )

                elif any(word in question for word in [
                    "with salary", "salary employees",
                    "employees salary"
                ]):
                    reason = "Salary condition is incomplete"
                    clarification = (
                        "Do you want to filter employees by salary? "
                        "Please provide a condition and amount, "
                        "such as above 40000."
                    )

        # Missing city
        if clarification is None:
            if "from" in question and entities["city"] is None:
                if any(word in question for word in [
                    "employees from", "employee from"
                ]):
                    reason = "Missing city"
                    clarification = (
                        "Which city should I use?"
                    )

        # Missing department
        if clarification is None:
            if "department" in question and entities["department"] is None:
                reason = "Missing department"
                clarification = (
                    "Which department do you want: "
                    "IT, HR, Finance, or Marketing?"
                )

        result = {
            "needs_clarification": clarification is not None,
            "reason": reason,
            "question": clarification
        }

        if clarification:
            self.pending_query = nlu_result
        else:
            self.pending_query = None

        return result

    # 2. Process user's clarification answer
    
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

        question = self.pending_query["original_question"].lower()
        intent = self.pending_query["intent"]
        entities = self.pending_query["entities"]

        import re

        # 1. CITY CLARIFICATION
        if "from" in question and entities["city"] is None:

            entities["city"] = answer.title()

        # 2. DEPARTMENT CLARIFICATION
        elif "department" in question and entities["department"] is None:

            valid_departments = {
                "it": "IT",
                "hr": "HR",
                "finance": "Finance",
                "marketing": "Marketing"
            }

            department = valid_departments.get(answer.lower())

            if department is None:
                return {
                    "success": False,
                    "message": "Please enter IT, HR, Finance, or Marketing."
                }

            entities["department"] = department

        # 3. AGGREGATE METRIC CLARIFICATION
        elif intent in ["MAX", "MIN", "AVERAGE", "SUM"] and entities["metric"] is None:

            if answer.lower() in ["salary", "salaries"]:
                entities["metric"] = "salary"

            elif answer.lower() == "age":
                entities["metric"] = "age"

            else:
                return {
                    "success": False,
                    "message": "Please answer salary or age."
                }

        # 4. SALARY CONDITION CLARIFICATION
        elif ("salary" in question or "salaries" in question) and entities["salary_condition"] is None:

            match = re.search(
                r"(greater than|more than|less than|equal to|above|below|over|under|>=|<=|>|<|=)?\s*₹?\s*(\d+(?:\.\d+)?)",
                answer.lower()
            )

            if not match:
                return {
                    "success": False,
                    "message": "Please provide a valid salary condition and amount."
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
                ">=": ">=",
                "<=": "<=",
                ">": ">",
                "<": "<",
                "=": "="
            }

            entities["salary_condition"] = {
                "operator": operator_map[operator_text],
                "value": float(match.group(2))
            }

        else:
            return {
                "success": False,
                "message": "Unable to understand the clarification answer."
            }

        result = self.pending_query

        result["clarification_answer"] = answer

        result["ambiguity"] = {
            "is_ambiguous": False,
            "reason": None,
            "clarification": None
        }

        self.pending_query = None

        return {
            "success": True,
            "message": "Clarification resolved successfully.",
            "resolved_query": result
        }


        # Resolve missing aggregate metric
        if entities["metric"] is None:
            if answer.lower() in ["salary", "salaries"]:
                entities["metric"] = "salary"

            elif answer.lower() == "age":
                entities["metric"] = "age"

            else:
                return {
                    "success": False,
                    "message": "Please answer salary or age."
                }

        # Resolve missing city
        elif "from" in question and entities["city"] is None:
            entities["city"] = answer.title()

        # Resolve missing department
        elif "department" in question and entities["department"] is None:
            valid_departments = {
                "it": "IT",
                "hr": "HR",
                "finance": "Finance",
                "marketing": "Marketing"
            }

            department = valid_departments.get(answer.lower())

            if department is None:
                return {
                    "success": False,
                    "message": "Please enter IT, HR, Finance, or Marketing."
                }

            entities["department"] = department

        # Resolve missing salary condition
        elif entities["salary_condition"] is None:

            import re

            match = re.search(
                r"(above|below|over|under|greater than|less than|"
                r"more than|equal to|>=|<=|>|<|=)?\s*₹?\s*(\d+(?:\.\d+)?)",
                answer.lower()
            )

            if not match:
                return {
                    "success": False,
                    "message": "Please provide a valid salary condition and amount."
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
                ">=": ">=",
                "<=": "<=",
                ">": ">",
                "<": "<",
                "=": "="
            }

            entities["salary_condition"] = {
                "operator": operator_map[operator_text],
                "value": float(match.group(2))
            }

        result = self.pending_query
        result["clarification_answer"] = answer
        result["ambiguity"] = {
            "is_ambiguous": False,
            "reason": None,
            "clarification": None
        }

        self.pending_query = None

        return {
            "success": True,
            "message": "Clarification resolved successfully.",
            "resolved_query": result
        }


# Testing
if __name__ == "__main__":

    from engine.nlu_engine import NLUEngine

    nlu = NLUEngine()
    clarification_engine = ClarificationEngine()

    questions = [
        "Show me employees with salary",
        "Show me employees from",
        "Show me employees in department",
        "Show average",
        "Show all employees from Jaipur"
    ]

    for question in questions:

        print("\n" + "=" * 60)
        print("USER QUESTION:", question)

        nlu_result = nlu.process_query(question)

        result = clarification_engine.analyze(nlu_result)

        print("CLARIFICATION RESULT:", result)

        if result["needs_clarification"]:
            print("SYSTEM ASKS:", result["question"])
