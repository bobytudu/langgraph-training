import json
import os
from typing import TypedDict
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. Define the State
# The state is the object that flows between nodes in our graph.
class State(TypedDict):
    question: str
    context: str
    answer: str

# 2. Initialize the LLM
# Using the model found in the project's config
llm = ChatOllama(model="kimi-k2.5:cloud")

# 3. Define the Node Functions

def retrieve(state: State):
    """
    Retrieval Node: Reads data from data.json and provides it as context.
    """
    print("--- [Node: Retrieve] Reading data.json ---")
    try:
        with open("data.json", "r") as f:
            data = json.load(f)
        
        # In a real RAG app, we'd use a vector store to retrieve relevant snippets.
        # Here, we format the entire JSON as context for our query.
        context = json.dumps(data, indent=2)
        return {"context": context}
    except FileNotFoundError:
        return {"context": "Error: data.json not found."}
    except json.JSONDecodeError:
        return {"context": "Error: Failed to decode data.json."}

def generate(state: State):
    """
    Generation Node: Uses the LLM to generate an answer based on question and context.
    """
    print("--- [Node: Generate] Producing answer ---")
    
    prompt = ChatPromptTemplate.from_template(
        "You are a factual assistant. Use the provided context to answer the user's question.\n"
        "If the answer isn't in the context, say that you don't know.\n\n"
        "CONTEXT:\n{context}\n\n"
        "QUESTION: {question}\n\n"
        "ANSWER:"
    )
    
    # Create the chain
    chain = prompt | llm | StrOutputParser()
    
    # Run the chain
    response = chain.invoke({
        "context": state["context"],
        "question": state["question"]
    })
    
    return {"answer": response}

# 4. Construct the LangGraph
# We define the flow: START -> retrieve -> generate -> END
workflow = StateGraph(State)

# Add nodes
workflow.add_node("retrieve", retrieve)
workflow.add_node("generate", generate)

# Add edges
workflow.add_edge(START, "retrieve")
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", END)

# Compile the graph into a runnable app
app = workflow.compile()

# 5. Interface for running the app
def ask_rag(query: str):
    print(f"\nQUERY: {query}")
    print("=" * 40)
    
    # Initial state
    inputs = {"question": query}
    
    # Invoke the graph
    result = app.invoke(inputs)
    
    print("-" * 40)
    print(f"RESULT: {result['answer']}")
    print("=" * 40)

if __name__ == "__main__":
    # Test queries
    ask_rag("How old is Bob?")
    ask_rag("Which city does Bob live in?")
    ask_rag("What is Bob's favorite food?") # This should test the 'I don't know' logic
