import logging

from app.llm.llm import router_llm
from app.prompts.prompts import guardrail_prompt
from app.prompts.prompts import router_prompt
from app.llm.llm import router_llm
from app.llm.llm import sql_llm
from app.prompts.prompts import sql_prompt
from app.llm.llm import response_llm
from app.prompts.prompts import response_prompt
from app.llm.llm import sql_llm
from app.prompts.prompts import sql_prompt
from app.tools.mysql_tool import run_sql_query
from app.llm.llm import response_llm
from app.prompts.prompts import analytics_prompt
from app.tools.schema_tool import get_schema
from app.tools.search_utils import get_search_hints, extract_search_values, generate_search_patterns

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def extract_classification(text, valid_values):
    """
    Extract a classification from LLM response by checking for valid values.
    Checks longer values first to avoid substring matching issues
    (e.g., NON_DATA_QUERY vs DATA_QUERY).
    """
    text_upper = text.upper()
    # Sort by length descending to check longer (more specific) values first
    sorted_values = sorted(valid_values, key=len, reverse=True)
    for value in sorted_values:
        if value in text_upper:
            return value
    return text.strip()


def guardrail_agent(state):
    logger.info("=== GUARDRAIL AGENT: Starting ===")
    logger.info(f"User query: {state['user_query']}")

    query = state["user_query"]

    prompt = guardrail_prompt.format(query=query)

    logger.info("Invoking LLM for guardrail check...")
    raw_result = router_llm.invoke(prompt).content.strip()
    logger.info(f"Raw LLM response: {raw_result}")
    
    result = extract_classification(raw_result, ["DATA_QUERY", "NON_DATA_QUERY"])
    logger.info(f"Extracted guardrail result: {result}")

    state["query_type"] = result

    if result == "NON_DATA_QUERY":
        logger.warning("Query blocked - non-data query detected")
        state["final_response"] = (
            "I can only answer questions related to the sales database."
        )

    logger.info("=== GUARDRAIL AGENT: Complete ===")
    return state




def router_agent(state):
    logger.info("=== ROUTER AGENT: Starting ===")
    logger.info(f"User query: {state['user_query']}")

    query = state["user_query"]

    prompt = router_prompt.format(query=query)

    logger.info("Invoking LLM for routing decision...")
    raw_result = router_llm.invoke(prompt).content.strip()
    logger.info(f"Raw LLM response: {raw_result}")
    
    result = extract_classification(raw_result, ["SQL_AGENT", "ANALYTICS_AGENT"])
    logger.info(f"Extracted route decision: {result}")

    state["route"] = result

    logger.info("=== ROUTER AGENT: Complete ===")
    return state




def sql_agent(state):
    logger.info("=== SQL AGENT: Starting ===")
    logger.info(f"User query: {state['user_query']}")

    query = state["user_query"]
    schema = state["schema"]
    
    # Generate search hints for flexible matching
    search_hints = get_search_hints(query)
    if search_hints:
        logger.info(f"Search hints generated for flexible matching")
    
    # Extract search values for logging
    search_values = extract_search_values(query)
    if search_values:
        logger.info(f"Detected search values: {search_values}")
        for val in search_values:
            patterns = generate_search_patterns(val)
            logger.info(f"Patterns for '{val}': {patterns[:5]}...")

    prompt = sql_prompt.format(query=query, schema=schema, search_hints=search_hints)

    logger.info("Invoking LLM to generate SQL query...")
    result = sql_llm.invoke(prompt).content.strip()
    logger.info(f"Generated SQL: {result}")

    state["sql_query"] = result

    logger.info("=== SQL AGENT: Complete ===")
    return state

from app.llm.llm import router_llm
from app.prompts.prompts import sql_validator_prompt


def sql_validator_agent(state):
    logger.info("=== SQL VALIDATOR AGENT: Starting ===")
    logger.info(f"SQL query to validate: {state['sql_query']}")

    sql_query = state["sql_query"]

    prompt = sql_validator_prompt.format(sql_query=sql_query)

    logger.info("Invoking LLM for SQL validation...")
    raw_result = router_llm.invoke(prompt).content.strip()
    logger.info(f"Raw LLM response: {raw_result}")
    
    result = extract_classification(raw_result, ["SAFE", "UNSAFE"])
    logger.info(f"Extracted validation result: {result}")

    state["sql_validation"] = result

    if result == "UNSAFE":
        logger.warning("SQL query marked as UNSAFE - blocking execution")
        state["final_response"] = "Generated SQL query is not safe."

    logger.info("=== SQL VALIDATOR AGENT: Complete ===")
    return state




def response_agent(state):
    logger.info("=== RESPONSE AGENT: Starting ===")
    logger.info(f"Generating response for query: {state['user_query']}")

    query = state["user_query"]
    result = state["sql_result"]
    logger.info(f"SQL result to format: {result}")

    prompt = response_prompt.format(
        query=query,
        result=result
    )

    logger.info("Invoking LLM to generate final response...")
    answer = response_llm.invoke(prompt).content

    state["final_response"] = answer
    logger.info(f"Final response generated: {answer[:100]}..." if len(answer) > 100 else f"Final response generated: {answer}")

    logger.info("=== RESPONSE AGENT: Complete ===")
    return state




def sql_execution_agent(state):
    logger.info("=== SQL EXECUTION AGENT: Starting ===")
    logger.info(f"Executing SQL query: {state['sql_query']}")

    sql_query = state["sql_query"]

    logger.info("Running SQL query against database...")
    result = run_sql_query(sql_query)
    logger.info(f"Query execution complete. Rows returned: {len(result) if isinstance(result, list) else 'N/A'}")

    state["sql_result"] = result

    logger.info("=== SQL EXECUTION AGENT: Complete ===")
    return state



def analytics_agent(state):
    logger.info("=== ANALYTICS AGENT: Starting ===")
    logger.info(f"Analyzing query: {state['user_query']}")

    query = state["user_query"]
    result = state["sql_result"]
    logger.info(f"SQL result for analysis: {result}")

    prompt = analytics_prompt.format(
        query=query,
        result=result
    )

    logger.info("Invoking LLM for analytics response...")
    response = response_llm.invoke(prompt)

    state["final_response"] = response.content
    logger.info(f"Analytics response generated: {response.content[:100]}..." if len(response.content) > 100 else f"Analytics response: {response.content}")

    logger.info("=== ANALYTICS AGENT: Complete ===")
    return state




def schema_agent(state):
    """
    Loads database schema into the state.
    """
    logger.info("=== SCHEMA AGENT: Starting ===")

    logger.info("Loading database schema...")
    schema = get_schema()

    state["schema"] = schema
    logger.info(f"Schema loaded successfully. Length: {len(schema)} characters")

    logger.info("=== SCHEMA AGENT: Complete ===")
    return state