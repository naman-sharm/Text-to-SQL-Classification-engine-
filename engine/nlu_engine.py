
import re


class NLUEngine:

    def __init__(self, schema=None):

        self.schema = schema or {}

        self.table_name = (
            next(iter(self.schema))
            if self.schema
            else "employees"
        )

    # NORMALIZE TEXT
    def normalize(self, text):

        return re.sub(
            r"[^a-z0-9()]+",
            " ",
            str(text).lower()
        ).strip()

    # DETECT INTENT
    def detect_intent(self, question):

        q = question.lower()

        if re.search(r"\b(count|how many|number of)\b", q):
            return "COUNT"

        if re.search(r"\b(average|avg|mean)\b", q):
            return "AVERAGE"

        if re.search(r"\b(sum|total)\b", q):
            return "SUM"

        if re.search(r"\b(highest|maximum|max)\b", q):
            return "MAX"

        if re.search(r"\b(lowest|minimum|min)\b", q):
            return "MIN"

        if re.search(r"\b(show|display|list|find|get|arrange)\b", q):
            return "SELECT"

        return "UNKNOWN"

    # GET COLUMN ALIASES DYNAMICALLY
    def get_column_aliases(self, column):

        normalized = self.normalize(column)

        aliases = {
            normalized,
            normalized.replace(" ", "")
        }

        return sorted(
            aliases,
            key=len,
            reverse=True
        )

    # GET TABLE COLUMNS
    def get_columns(self):

        return self.schema.get(
            self.table_name,
            []
        )

    # DETECT COLUMNS IN QUESTION
    def find_mentioned_columns(self, question):

        q = self.normalize(question)

        matched = []

        for column_info in self.get_columns():

            column = column_info["column"]

            aliases = self.get_column_aliases(column)

            for alias in aliases:

                pattern = (
                    r"(?<!\w)"
                    + re.escape(alias)
                    + r"(?!\w)"
                )

                if re.search(pattern, q):

                    matched.append(column)
                    break

        return matched

    # CHECK NUMERIC COLUMN
    def is_numeric_column(self, column_info):

        data_type = str(
            column_info.get("type", "")
        ).upper()

        numeric_types = [
            "INT",
            "REAL",
            "FLOAT",
            "DOUBLE",
            "DECIMAL",
            "NUMERIC"
        ]

        return any(
            data_type.startswith(t)
            for t in numeric_types
        )

    # EXTRACT FILTERS DYNAMICALLY
    def extract_filters(self, question):

        q = self.normalize(question)

        columns = self.get_columns()

        candidates = []

        operator_pattern = (
            r"(?:is\s+)?"
            r"(greater than or equal to|"
            r"less than or equal to|"
            r"greater than|less than|"
            r"more than|"
            r"above|below|over|under|"
            r"equal to|equals|"
            r">=|<=|!=|>|<|=)"
        )

        operators = {
            "greater than": ">",
            "more than": ">",
            "above": ">",
            "over": ">",
            "less than": "<",
            "below": "<",
            "under": "<",
            "greater than or equal to": ">=",
            "less than or equal to": "<=",
            "equal to": "=",
            "equals": "=",
            ">=": ">=",
            "<=": "<=",
            "!=": "!=",
            ">": ">",
            "<": "<",
            "=": "="
        }

        for column_info in columns:

            column = column_info["column"]

            aliases = self.get_column_aliases(column)

            for alias in aliases:

                escaped_alias = re.escape(alias)

                # NUMERIC FILTERS
                if self.is_numeric_column(column_info):

                    pattern = (
                        r"(?<!\w)"
                        + escaped_alias
                        + r"\s+"
                        + operator_pattern
                        + r"\s+"
                        + r"(-?\d+(?:\.\d+)?)"
                        + r"(?!\w)"
                    )

                    for match in re.finditer(pattern, q):

                        operator_text = match.group(1)

                        candidates.append({

                            "column": column,

                            "operator": operators[operator_text],

                            "value": float(match.group(2)),

                            "start": match.start(),

                            "end": match.end()

                        })

                # CATEGORICAL FILTERS
                else:

                    pattern = (
                        r"(?<!\w)"
                        + escaped_alias
                        + r"\s+(?:is|equals|equal to|=)\s+"
                        + r"([a-z0-9][a-z0-9 ]*?)"
                        + r"(?=\s+(?:and|or|with|where)\b|[()]|$)"
                    )

                    for match in re.finditer(pattern, q):

                        value = match.group(1).strip()

                        if value:

                            candidates.append({

                                "column": column,

                                "operator": "=",

                                "value": value,

                                "start": match.start(),

                                "end": match.end()

                            })

        # SORT FILTERS BY QUESTION POSITION
        candidates.sort(
            key=lambda item: (
                item["start"],
                -(item["end"] - item["start"])
            )
        )

        # REMOVE DUPLICATE / OVERLAPPING MATCHES
        accepted = []

        accepted_spans = []

        for item in candidates:

            duplicate = any(
                item["start"] < end
                and item["end"] > start
                for start, end in accepted_spans
            )

            if duplicate:
                continue

            accepted.append(item)

            accepted_spans.append((
                item["start"],
                item["end"]
            ))

        filters = []

        # EXTRACT LOGICAL OPERATORS AND PARENTHESES
        for index, item in enumerate(accepted):

            if index == 0:

                before = q[:item["start"]]

                logical_operator = None

                open_parentheses = before.count("(")

            else:

                previous = accepted[index - 1]

                between = q[
                    previous["end"]:item["start"]
                ]

                if re.search(r"\bor\b", between):

                    logical_operator = "OR"

                elif re.search(r"\band\b", between):

                    logical_operator = "AND"

                else:

                    logical_operator = "AND"

                open_parentheses = between.count("(")

            if index < len(accepted) - 1:

                next_item = accepted[index + 1]

                after = q[
                    item["end"]:next_item["start"]
                ]

            else:

                after = q[item["end"]:]

            close_parentheses = after.count(")")

            filters.append({

                "column": item["column"],

                "operator": item["operator"],

                "value": item["value"],

                "logical_operator": logical_operator,

                "open_parentheses": open_parentheses,

                "close_parentheses": close_parentheses

            })

        return filters

    # EXTRACT SORTING DYNAMICALLY
    def extract_sort(self, question):

        q = self.normalize(question)

        sort_pattern = (
            r"\b(sorted\s+by|sort\s+by|order\s+by|"
            r"arrange\s+by)\b"
        )

        sort_match = re.search(sort_pattern, q)

        direction = None

        if re.search(
            r"\b(ascending|asc|lowest\s+to\s+highest|"
            r"smallest\s+to\s+largest|low\s+to\s+high)\b",
            q
        ):

            direction = "ASC"

        elif re.search(
            r"\b(descending|desc|highest\s+to\s+lowest|"
            r"largest\s+to\s+smallest|high\s+to\s+low)\b",
            q
        ):

            direction = "DESC"

        if not sort_match:
            return None

        matched_columns = self.find_mentioned_columns(question)

        sorting_text = q[sort_match.end():]

        sort_column = None

        for column in matched_columns:

            aliases = self.get_column_aliases(column)

            for alias in aliases:

                pattern = (
                    r"(?<!\w)"
                    + re.escape(alias)
                    + r"(?!\w)"
                )

                if re.search(pattern, sorting_text):

                    sort_column = column
                    break

            if sort_column:
                break

        if not sort_column:
            return None

        if direction is None:
            direction = "ASC"

        return {
            "column": sort_column,
            "direction": direction
        }

    # EXTRACT ENTITIES
    def extract_entities(self, question):

        matched_columns = self.find_mentioned_columns(
            question
        )

        filters = self.extract_filters(question)

        sort = self.extract_sort(question)

        intent = self.detect_intent(question)

        metric = None

        if intent in ["AVERAGE", "MAX", "MIN", "SUM"]:

            if matched_columns:

                metric = matched_columns[0]

        entities = {

            "table": self.table_name,

            "city": None,

            "department": None,

            "salary_condition": None,

            "age_condition": None,

            "metric": metric,

            "matched_columns": matched_columns,

            "filters": filters,

            "sort": sort

        }

        # BACKWARD COMPATIBILITY
        for item in filters:

            column = item["column"].lower()

            if column == "city" and item["operator"] == "=":

                entities["city"] = item["value"].title()

            elif column == "department" and item["operator"] == "=":

                entities["department"] = item["value"].title()

            elif column == "salary":

                entities["salary_condition"] = {

                    "operator": item["operator"],

                    "value": item["value"]

                }

            elif column == "age":

                entities["age_condition"] = {

                    "operator": item["operator"],

                    "value": item["value"]

                }

        return entities

    # DETECT AMBIGUITY
    def detect_ambiguity(self, question, intent, entities):

        if intent == "UNKNOWN":

            return {

                "is_ambiguous": True,

                "reason": "Unable to understand the user's intent.",

                "clarification": (
                    "Would you like to show, count, "
                    "or analyze data?"
                )

            }

        if intent in ["MAX", "MIN", "AVERAGE", "SUM"]:

            if entities["metric"] is None:

                return {

                    "is_ambiguous": True,

                    "reason": "Metric is missing.",

                    "clarification": (
                        "Which column would you like to analyze?"
                    )

                }

        return {

            "is_ambiguous": False,

            "reason": None,

            "clarification": None

        }

    # PROCESS QUERY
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


# TESTING
if __name__ == "__main__":

    from engine.schema_engine import SchemaEngine

    schema_engine = SchemaEngine(
        "uploads/uploaded_data.db"
    )

    schema = schema_engine.extract_schema()

    nlu = NLUEngine(schema)

    questions = [

        "Count total records",

        "Show records where Soil_pH is greater than 7",

        "Find records where Humidity above 70",

        "Show records where Soil_Moisture is less than 30",

        "Show average Soil_Moisture",

        "Show records where Irrigation_Need is High",

        "Show records where Soil_pH is greater than 7 AND Humidity is greater than 60",

        "Show records where Soil_pH is greater than 7 OR Humidity is greater than 60",

        "Show records where Irrigation_Need is High AND Region is South",

        "Show records where Soil_pH is greater than 7 AND (Humidity is greater than 60 OR Temperature_C is greater than 30)",

        "Show records where (Soil_pH is greater than 7 OR Humidity is greater than 60) AND Temperature_C is greater than 30",

        "Show cell phones sorted by price in ascending order",

        "Show cell phones sorted by price in descending order",

        "Show cell phones order by price ASC",

        "Show cell phones order by price DESC"

    ]

    for question in questions:

        print("\n" + "=" * 60)

        print("QUESTION:", question)

        result = nlu.process_query(question)

        print("INTENT:", result["intent"])

        print("FILTERS:", result["entities"]["filters"])

        print("SORT:", result["entities"]["sort"])
