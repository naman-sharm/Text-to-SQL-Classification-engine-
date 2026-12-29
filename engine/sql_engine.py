
class SQLEngine:

    def __init__(self, schema=None):
        self.schema = schema or {}

    def quote_identifier(self, name):
        return '"' + str(name).replace('"', '""') + '"'

    def find_column(self, table_name, column_name):

        if table_name not in self.schema:
            return None

        available_columns = [
            col["column"] for col in self.schema[table_name]
        ]

        for column in available_columns:
            if column.lower() == str(column_name).lower():
                return column

        normalize = lambda value: (
            str(value).lower()
            .replace("_", "")
            .replace(" ", "")
            .replace("-", "")
        )

        requested = normalize(column_name)

        for column in available_columns:
            if normalize(column) == requested:
                return column

        return None

    def get_table_name(self, entities):

        requested_table = entities.get("table")

        if requested_table in self.schema:
            return requested_table

        if len(self.schema) == 1:
            return next(iter(self.schema))

        return None

    def is_numeric_type(self, data_type):

        data_type = str(data_type).upper()

        numeric_types = (
            "INT", "REAL", "FLOAT",
            "DOUBLE", "DECIMAL", "NUMERIC"
        )

        return any(data_type.startswith(t) for t in numeric_types)

    def build_conditions(self, table_name, entities):

        conditions = []

        filters = entities.get("filters", [])

        for item in filters:

            column_name = item.get("column")
            operator = item.get("operator")
            value = item.get("value")

            actual_column = self.find_column(
                table_name, column_name
            )

            if not actual_column:
                continue

            allowed_operators = [
                ">", "<", ">=", "<=", "=",
                "!=", "LIKE", "NOT LIKE"
            ]

            if operator not in allowed_operators:
                continue

            quoted_column = self.quote_identifier(actual_column)

            column_info = next(
                (
                    col for col in self.schema[table_name]
                    if col["column"] == actual_column
                ),
                {}
            )

            data_type = column_info.get("type", "")

            if self.is_numeric_type(data_type):

                if operator in ["LIKE", "NOT LIKE"]:
                    continue

                try:
                    numeric_value = float(value)
                except (ValueError, TypeError):
                    continue

                if not numeric_value == numeric_value:
                    continue

                condition = (
                    f"{quoted_column} {operator} {numeric_value}"
                )

            else:

                if operator not in [
                    "=", "!=", "LIKE", "NOT LIKE"
                ]:
                    continue

                escaped_value = str(value).replace("'", "''")

                if operator == "=":
                    condition = (
                        f"LOWER({quoted_column}) = "
                        f"LOWER('{escaped_value}')"
                    )

                elif operator == "!=":
                    condition = (
                        f"LOWER({quoted_column}) != "
                        f"LOWER('{escaped_value}')"
                    )

                elif operator == "LIKE":
                    condition = (
                        f"LOWER({quoted_column}) LIKE "
                        f"LOWER('%{escaped_value}%')"
                    )

                else:
                    condition = (
                        f"LOWER({quoted_column}) NOT LIKE "
                        f"LOWER('%{escaped_value}%')"
                    )

            logical_operator = item.get("logical_operator")

            if logical_operator not in ["AND", "OR"]:
                logical_operator = None

            conditions.append({
                "condition": condition,
                "logical_operator": logical_operator,
                "open_parentheses": item.get(
                    "open_parentheses", 0
                ),
                "close_parentheses": item.get(
                    "close_parentheses", 0
                )
            })

        return conditions

    def combine_conditions(self, conditions):

        if not conditions:
            return ""

        combined = ""
        depth = 0

        for index, item in enumerate(conditions):

            try:
                open_count = int(item.get("open_parentheses", 0))
                close_count = int(item.get("close_parentheses", 0))
            except (ValueError, TypeError):
                return ""

            if open_count < 0 or close_count < 0:
                return ""

            logical_operator = item.get("logical_operator")

            if index == 0:

                if logical_operator is not None:
                    return ""

            else:

                if logical_operator not in ["AND", "OR"]:
                    logical_operator = "AND"

                combined += f" {logical_operator} "

            depth += open_count

            combined += (
                "(" * open_count
                + item["condition"]
                + ")" * close_count
            )

            depth -= close_count

            if depth < 0:
                return ""

        if depth != 0:
            return ""

        return combined

    # NEW: Dynamic sorting support
    def build_order_by(self, table_name, entities):

        sort = entities.get("sort")

        if not sort:
            return ""

        column_name = sort.get("column")
        direction = str(
            sort.get("direction", "ASC")
        ).upper()

        # Validate sorting direction
        if direction not in ["ASC", "DESC"]:
            return ""

        # Find actual column from uploaded dataset
        actual_column = self.find_column(
            table_name, column_name
        )

        if not actual_column:
            return ""

        quoted_column = self.quote_identifier(actual_column)

        return f"ORDER BY {quoted_column} {direction}"

    def generate_sql(self, nlu_result):

        if not self.schema:
            return None

        intent = nlu_result.get("intent")
        entities = nlu_result.get("entities", {})

        table_name = self.get_table_name(entities)

        if not table_name:
            return None

        quoted_table = self.quote_identifier(table_name)

        if intent == "SELECT":

            query = f"SELECT * FROM {quoted_table}"

        elif intent == "COUNT":

            query = f"SELECT COUNT(*) FROM {quoted_table}"

        elif intent in ["MAX", "MIN", "AVERAGE", "SUM"]:

            metric = entities.get("metric")

            if not metric:

                matched_columns = entities.get(
                    "matched_columns", []
                )

                if matched_columns:
                    metric = matched_columns[0]

            if not metric:
                return None

            actual_metric = self.find_column(
                table_name, metric
            )

            if not actual_metric:
                return None

            quoted_metric = self.quote_identifier(actual_metric)

            aggregate_functions = {
                "MAX": "MAX",
                "MIN": "MIN",
                "AVERAGE": "AVG",
                "SUM": "SUM"
            }

            function = aggregate_functions[intent]

            query = (
                f"SELECT {function}({quoted_metric}) "
                f"FROM {quoted_table}"
            )

        else:
            return None

        # Add WHERE conditions
        conditions = self.build_conditions(
            table_name, entities
        )

        combined_conditions = self.combine_conditions(
            conditions
        )

        if combined_conditions:
            query += " WHERE " + combined_conditions

        # Add ORDER BY only for SELECT queries
        if intent == "SELECT":

            order_by = self.build_order_by(
                table_name, entities
            )

            if order_by:
                query += " " + order_by

        return query + ";"


if __name__ == "__main__":

    from engine.schema_engine import SchemaEngine
    from engine.nlu_engine import NLUEngine

    db_path = "uploads/uploaded_data.db"

    schema_engine = SchemaEngine(db_path)
    schema = schema_engine.extract_schema()

    nlu = NLUEngine(schema)
    sql_engine = SQLEngine(schema)

    questions = [

        "Show cell phones where price is greater than 20000",

        "Show cell phones sorted by price in ascending order",

        "Show cell phones sorted by price in descending order",

        "Show cell phones where price is greater than 20000 sorted by price ascending",

        "Show cell phones where price is greater than 20000 sorted by price descending"

    ]

    for question in questions:

        print("\n" + "=" * 60)
        print("QUESTION:", question)

        nlu_result = nlu.process_query(question)

        sql_query = sql_engine.generate_sql(nlu_result)

        print("GENERATED SQL:", sql_query)
