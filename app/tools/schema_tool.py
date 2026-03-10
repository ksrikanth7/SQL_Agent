import mysql.connector
from config.settings import DB_HOST, DB_USER, DB_PASSWORD, DATABASE_CONFIG


def get_schema():

    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DATABASE_CONFIG["name"]
    )

    cursor = conn.cursor()

    cursor.execute("DESCRIBE sales_data")

    columns = cursor.fetchall()

    schema = "\n".join([f"{col[0]} ({col[1]})" for col in columns])

    cursor.close()
    conn.close()

    return schema