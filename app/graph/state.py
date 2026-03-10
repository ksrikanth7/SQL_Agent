from typing import TypedDict, Optional, Any

class AgentState(TypedDict):
    user_query:str
    query_type:Optional[str]
    sql_query:Optional[str]
    sql_result:Optional[str]
    final_response:Optional[str]
    error:Optional[str]
    schema: Optional[str]


