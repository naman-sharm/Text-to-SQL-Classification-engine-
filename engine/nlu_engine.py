
from html import entities
from html import entities
import re


class NLUEngine:

    def __init__(self):
        self.table_name = "employees"

    # 1. Detect user intent
    def detect_intent(self, question):

        question = question.lower()

        if any(word in question for word in ["count", "how many", "number of"]):
            return "COUNT"

        if any(word in question for word in ["average", "avg", "mean"]):
            return "AVERAGE"

        if any(word in question for word in ["total", "sum"]):
            return "SUM"

        if any(word in question for word in ["highest", "maximum", "max"]):
            return "MAX"

        if any(word in question for word in ["lowest", "minimum", "min"]):
            return "MIN"

        if any(word in question for word in ["show", "display", "list", "find", "get"]):
            return "SELECT"

        return "UNKNOWN"

    # 2. Detect entities and filters
    def extract_entities(self, question):

        question_lower = question.lower()

        entities = {
            "table": self.table_name,
            "city": None,
            "department": None,
            "salary_condition": None,
            "age_condition": None,
            "metric": None
        }

        # Detect city
        cities = [
            "jaipur", "delhi", "mumbai",
            "alwar", "bangalore"
        ]

        for city in cities:
            if re.search(r"\b" + city + r"\b", question_lower):
                entities["city"] = city.title()
                break

        # Detect department
        departments = ["it", "hr", "finance", "marketing"]

        for department in departments:
            if re.search(r"\b" + department + r"\b", question_lower):
                entities["department"] = department.upper() if department == "it" else department.title()
                break

        # Detect salary condition
        salary_match = re.search(
            r"(salary|salaries)\s*(above|greater than|more than|over|below|less than|under|equal to|equals|=|>=|<=|>|<)\s*(\d+)",
            question_lower
        )

        if salary_match:
            operator = salary_match.group(2)
            value = float(salary_match.group(3))

            operators = {
                "above": ">",
                "greater than": ">",
                "more than": ">",
                "over": ">",
                "below": "<",
                "less than": "<",
                "under": "<",
                "equal to": "=",
                "equals": "=",
                "=": "=",
                ">=": ">=",
                "<=": "<=",
                ">": ">",
                "<": "<"
            }

            entities["salary_condition"] = {
                "operator": operators[operator],
                "value": value
            }

        # Detect age condition
        age_match = re.search(
            r"age\s*(above|greater than|more than|over|below|less than|under|equal to|=|>=|<=|>|<)\s*(\d+)",
            question_lower
        )

        if age_match:
            operator = age_match.group(1)
            value = int(age_match.group(2))

            operators = {
                "above": ">",
                "greater than": ">",
                "more than": ">",
                "over": ">",
                "below": "<",
                "less than": "<",
                "under": "<",
                "equal to": "=",
                "=": "=",
                ">=": ">=",
                "<=": "<=",
                ">": ">",
                "<": "<"
            }

            entities["age_condition"] = {
                "operator": operators[operator],
                "value": value
            }

        # Detect aggregate metric
        if "salary" in question_lower or "salaries" in question_lower:
            entities["metric"] = "salary"

        elif re.search(r"\bage\b", question_lower):
            entities["metric"] = "age"

        else:
            entities["metric"] = None

        return entities

    # 3. Detect ambiguity
    def detect_ambiguity(self, question, intent, entities):

        if intent == "UNKNOWN":
            return {
                "is_ambiguous": True,
                "reason": "Unable to understand the user's intent.",
                "clarification": "Would you like to show, count, or analyze employees?"
            }

        if intent in ["MAX", "MIN", "AVERAGE", "SUM"]:

            if entities["metric"] is None:
                return {
                    "is_ambiguous": True,
                    "reason": "Metric is missing.",
                    "clarification": "Which field would you like to analyze: salary or age?"
                }

        return {
            "is_ambiguous": False,
            "reason": None,
            "clarification": None
        }

    # 4. Process complete natural language query
    def process_query(self, question):

        intent = self.detect_intent(question)

        entities = self.extract_entities(question)

        ambiguity = self.detect_ambiguity(
            question,
            intent,
            entities
        )

        return {
            "original_question": question,
            "intent": intent,
            "entities": entities,
            "ambiguity": ambiguity
        }


# Testing
if __name__ == "__main__":

    nlu = NLUEngine()

    questions = [
        "Show me all employees from Jaipur",
        "Show me employees with salary above 30000",
        "How many employees are there?",
        "Find employees in IT department",
        "Show highest salary employee",
        "Show average salary"
    ]

    for question in questions:

        print("\n" + "=" * 60)
        print("USER QUESTION:", question)

        result = nlu.process_query(question)

        print("\nNLU RESULT:")
        print(result)
