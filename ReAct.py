from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

@tool
def add(a: int, b: int):
    """Add two numbers"""
    return a + b

@tool
def substract(a: int, b: int):
    """Substract two numbers"""
    return a - b
  
@tool
def multiply(a: int, b: int):
    """Multiply two numbers"""
    return a * b

tools = [add, substract, multiply]
model = ChatOllama(model='llama3.1:8b')
tool_node = ToolNode(tools)

def model_call(state: AgentState) -> AgentState:
    system_prompt = """You are a helpful assistant that can answer questions and perform simple math operations.
    For math operations, use the available tools.
    Always use the tools for math operations. if query is about math operation and you don't have tools to solve it just 
    say you can not solve it
    """
    response = model.invoke([system_prompt] + state['messages'])
    return {'messages': [response]}

def should_continue(state: AgentState) -> str:
    last_message = state['messages'][-1]
    if last_message.tool_calls:
        return "continue"
    return "end"

graph = StateGraph(AgentState)
graph.add_node('model_call', model_call)

tool_node = ToolNode(tools)
graph.add_node('tools', tool_node)

graph.set_entry_point('model_call')

graph.add_conditional_edges('model_call', should_continue, {
  'continue': 'tools',
  'end': END
})

graph.add_edge('tools', 'model_call')

app = graph.compile()
res = app.invoke({"messages": [HumanMessage(content="add 23 and 45 and multiply the result with 120")]})
print(res["messages"][-1].content, res['messages'][-1].tool_calls)


