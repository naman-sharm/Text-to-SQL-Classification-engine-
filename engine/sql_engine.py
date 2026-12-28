
class SQLEngine:

    def __init__(self):
        self.table_name = "employees"

    def generate_sql(self, nlu_result):

        intent = nlu_result["intent"]
        entities = nlu_result["entities"]

        query = ""
        conditions = []

        # SELECT QUERY
        if intent == "SELECT":
            query = f"SELECT * FROM {self.table_name}"

        # COUNT QUERY
        elif intent == "COUNT":
            query = f"SELECT COUNT(*) FROM {self.table_name}"

        # AGGREGATE QUERIES
        elif intent in ["MAX", "MIN", "AVERAGE", "SUM"]:

            metric = entities["metric"]

            if metric is None:
                return None

            if intent == "MAX":
                query = f"SELECT MAX({metric}) FROM {self.table_name}"

            elif intent == "MIN":
                query = f"SELECT MIN({metric}) FROM {self.table_name}"

            elif intent == "AVERAGE":
                query = f"SELECT AVG({metric}) FROM {self.table_name}"

            elif intent == "SUM":
                query = f"SELECT SUM({metric}) FROM {self.table_name}"

        else:
            return None

        # CITY CONDITION
        if entities["city"]:
            conditions.append(
                f"city = '{entities['city']}'"
            )

        # DEPARTMENT CONDITION
        if entities["department"]:
            conditions.append(
                f"department = '{entities['department']}'"
            )

        # SALARY CONDITION
        if entities["salary_condition"]:
            operator = entities["salary_condition"]["operator"]
            value = entities["salary_condition"]["value"]

            conditions.append(
                f"salary {operator} {value}"
            )

        # AGE CONDITION
        if entities["age_condition"]:
            operator = entities["age_condition"]["operator"]
            value = entities["age_condition"]["value"]

            conditions.append(
                f"age {operator} {value}"
            )

        # ADD WHERE CLAUSE
        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        return query + ";"


if __name__ == "__main__":

    from engine.nlu_engine import NLUEngine

    nlu = NLUEngine()
    sql_engine = SQLEngine()

    questions = [
        "Show me all employees from Jaipur",
        "Find employees in IT department",
        "Show me employees with salary above 40000",
        "How many employees are there?",
        "Show highest salary",
        "Show average salary"
    ]

    for question in questions:

        print("\n" + "=" * 60)
        print("USER QUESTION:", question)

        nlu_result = nlu.process_query(question)

        sql_query = sql_engine.generate_sql(nlu_result)

        print("GENERATED SQL:", sql_query)
