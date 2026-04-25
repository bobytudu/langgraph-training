from typing import Annotated, TypedDict
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage
import os

# 1. Define the State
# We use a TypedDict with a 'messages' key. 
# 'add_messages' ensures new messages are appended to the existing list.
class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# 2. Initialize the Ollama Model
# Using the model specified: kimi-k2.5:cloud
llm = ChatOllama(model="llama3.1:8b")

# 3. Define the Node Function
# This function takes the current state and returns an update.
def chatbot(state: State):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

# 4. Build the Graph
graph_builder = StateGraph(State)

# Add our node
graph_builder.add_node("chatbot", chatbot)

# Define the workflow
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

# Compile the graph
graph = graph_builder.compile()

# 5. Run the Application
def run_example(query: str):
    print(f"Query: {query}")
    print("-" * 20)
    
    # Stream events from the graph
    inputs = {"messages": [HumanMessage(content=query)]}
    for event in graph.stream(inputs):
        for value in event.values():
            # Get the last message from the updated state
            message = value["messages"][-1]
            print(f"Assistant: {message.content}")

if __name__ == "__main__":
    test_query = "Who are you and what can you do?"
    run_example(test_query)
