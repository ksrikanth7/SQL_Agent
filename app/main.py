import logging
from app.graph.builder import build_graph
from app.tools.mysql_tool import check_sql_connection

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

graph = build_graph()


def run_app():
    
    # Check SQL connection before starting
    logger.info("=== Starting SQL Agent ===")
    if not check_sql_connection():
        logger.error("SQL connection not established. Exiting application.")
        print("ERROR: Unable to connect to the database. Please check your database configuration.")
        return
    
    logger.info("SQL connection verified. Ready to accept queries.")

    while True:

        user_query = input("Ask question: ")

        if user_query.lower() == "exit":
            logger.info("User requested exit. Shutting down.")
            break

        state = {
            "user_query": user_query
        }

        result = graph.invoke(state)

        print(result.get("final_response"))


if __name__ == "__main__":
    run_app()