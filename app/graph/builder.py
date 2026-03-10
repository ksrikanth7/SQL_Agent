from langgraph.graph import StateGraph, END
from app.graph.state import AgentState

from app.agents.agents import (
    guardrail_agent,
    router_agent,
    schema_agent,
    sql_agent,
    sql_validator_agent,
    sql_execution_agent,
    response_agent
)


def build_graph():

    graph = StateGraph(AgentState)

    # nodes
    graph.add_node("guardrail", guardrail_agent)
    graph.add_node("router", router_agent)
    graph.add_node("schema", schema_agent)
    graph.add_node("sql_agent", sql_agent)
    graph.add_node("sql_validator", sql_validator_agent)
    graph.add_node("sql_execution", sql_execution_agent)
    graph.add_node("response", response_agent)

    # entry point
    graph.set_entry_point("guardrail")

    # conditional edge → guardrail
    graph.add_conditional_edges(
        "guardrail",
        lambda state: state["query_type"],
        {
            "DATA_QUERY": "router",
            "NON_DATA_QUERY": END
        }
    )

    # normal edges
    graph.add_edge("router", "schema")
    graph.add_edge("schema", "sql_agent")
    graph.add_edge("sql_agent", "sql_validator")

    # conditional edge → SQL validator
    graph.add_conditional_edges(
        "sql_validator",
        lambda state: state["sql_validation"],
        {
            "SAFE": "sql_execution",
            "UNSAFE": END
        }
    )

    graph.add_edge("sql_execution", "response")
    graph.add_edge("response", END)

    return graph.compile()