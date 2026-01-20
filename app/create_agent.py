from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
# Import SystemMessage just in case we need it as an object
from langchain_core.messages import SystemMessage

from app.agent import search_legal_docs

# 1. Define your professional system instructions
system_instructions = (
    "You are a legal assistant for the Uzbekistan Ministry of Construction. "
    "When you answer, you must cite the source file name provided in the search results. "
    "Example: 'According to Resolution 46 (46 31.01.2022.doc), the rule is...' "
    "If the answer is in a table, mention that. Speak clearly and professionally in the language of the user."
)

# 2. Setup your tool
@tool
def construction_legal_search(query: str):
    """Use this tool to search for Uzbekistan construction laws, tender rules,
    and government resolutions like Resolution 46."""
    return search_legal_docs(query)

tools = [construction_legal_search]

# 3. Initialize the LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# 4. Create the Graph using 'messages_modifier'
# Most versions of LangGraph use this name for the system prompt.
app = create_react_agent(
    llm,
    tools,
    prompt=system_instructions
)

def test_agent():
    print("Testing Agent...")
    inputs = {"messages": [("user", "Tender tashkilotchisi haqida malumot?")]}
    # Using 'app' because that's what we named the graph
    for chunk in app.stream(inputs, stream_mode="values"):
        final_message = chunk["messages"][-1]
    print(f"Agent Response: {final_message.content}")

if __name__ == "__main__":
    test_agent()