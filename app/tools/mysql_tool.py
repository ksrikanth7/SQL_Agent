import mysql.connector
import logging
from config.settings import DB_HOST, DB_USER, DB_PASSWORD, DATABASE_CONFIG

logger = logging.getLogger(__name__)


def check_sql_connection():
    """
    Check if SQL connection can be established.
    Returns True if connected, False otherwise.
    """
    try:
        logger.info("Checking SQL connection...")
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DATABASE_CONFIG["name"]
        )
        conn.close()
        logger.info("SQL connection successful.")
        return True
    except mysql.connector.Error as e:
        logger.error(f"SQL connection failed: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error checking SQL connection: {e}")
        return False


def run_sql_query(query):

    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DATABASE_CONFIG["name"]
    )

    cursor = conn.cursor()

    cursor.execute(query)

    result = cursor.fetchall()

    cursor.close()
    conn.close()

    return result