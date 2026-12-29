
import os
import re
import sqlite3
import pandas as pd


class FileHandler:

    def __init__(self):

        BASE_DIR = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        self.upload_dir = os.path.join(
            BASE_DIR,
            "uploads"
        )

        os.makedirs(self.upload_dir, exist_ok=True)

    # CLEAN TABLE NAME
    def clean_table_name(self, name):

        name = os.path.splitext(name)[0]

        name = re.sub(
            r"\W+",
            "_",
            name.lower()
        )

        name = name.strip("_")

        if not name:
            name = "uploaded_data"

        if name[0].isdigit():
            name = "table_" + name

        return name

    # UPLOAD FILE
    def upload_file(self, uploaded_file):

        filename = os.path.basename(uploaded_file.name)

        extension = os.path.splitext(filename)[1].lower()

        if extension not in [".csv", ".xlsx"]:

            return {
                "success": False,
                "message": "Only CSV and XLSX files are supported."
            }

        file_path = os.path.join(
            self.upload_dir,
            filename
        )

        database_path = os.path.join(
            self.upload_dir,
            "uploaded_data.db"
        )

        try:

            # SAVE UPLOADED FILE
            with open(file_path, "wb") as file:

                file.write(
                    uploaded_file.getbuffer()
                )

            # READ FILE BEFORE REPLACING DATABASE
            if extension == ".csv":

                df = pd.read_csv(file_path)

                if df.empty:
                    return {
                        "success": False,
                        "message": "CSV file is empty."
                    }

                datasets = {
                    self.clean_table_name(filename): df
                }

            else:

                sheets = pd.read_excel(
                    file_path,
                    sheet_name=None
                )

                if not sheets:
                    return {
                        "success": False,
                        "message": "Excel file has no sheets."
                    }

                datasets = {}

                for sheet_name, df in sheets.items():

                    if df.empty:
                        continue

                    table_name = self.clean_table_name(
                        sheet_name
                    )

                    datasets[table_name] = df

            if not datasets:

                return {
                    "success": False,
                    "message": "No data found in the uploaded file."
                }

            # REMOVE OLD UPLOADED DATABASE
            if os.path.exists(database_path):

                os.remove(database_path)

            # CREATE FRESH DATABASE
            tables = []
            schema = {}

            conn = sqlite3.connect(database_path)

            try:

                for table_name, df in datasets.items():

                    df.to_sql(
                        table_name,
                        conn,
                        if_exists="replace",
                        index=False
                    )

                    tables.append(table_name)

                    schema[table_name] = [
                        {
                            "column": str(column),
                            "type": str(df[column].dtype)
                        }
                        for column in df.columns
                    ]

            finally:

                conn.close()

            return {
                "success": True,
                "message": "File uploaded successfully!",
                "database_path": database_path,
                "tables": tables,
                "schema": schema
            }

        except Exception as e:

            return {
                "success": False,
                "message": f"Upload Error: {str(e)}"
            }


if __name__ == "__main__":

    handler = FileHandler()

    print("File Handler module is ready!")
    print("Upload directory:", handler.upload_dir)
