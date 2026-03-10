from langchain_community.chat_models import ChatOllama
from config.settings import MODEL_CONFIG


# All agents now use local Ollama model
local_llm = ChatOllama(
    model=MODEL_CONFIG["local_model"]
)

router_llm = local_llm
sql_llm = local_llm
response_llm = local_llm