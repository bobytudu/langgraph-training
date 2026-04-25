from typing import TypedDict, Literal
from langgraph.graph import StateGraph, START, END
from print_graph import saveGraph

class State(TypedDict):
    input: str
    output: str

def input_node(state: State):
    print("---INPUT NODE---")
    return state

def router(state: State) -> Literal["polite", "default"]:
    print("---ROUTING---")
    if "hello" in state["input"].lower():
        return "polite"
    return "default"

def polite_response(state: State):
    print("---POLITE RESPONSE---")
    return {"output": "Hello there! How can I help you today?"}

def default_response(state: State):
    print("---DEFAULT RESPONSE---")
    return {"output": "I received your message: " + state["input"]}

# Build the graph
builder = StateGraph(State)

builder.add_node("input_node", input_node)
builder.add_node("polite_response", polite_response)
builder.add_node("default_response", default_response)

builder.add_edge(START, "input_node")

builder.add_conditional_edges(
    "input_node",
    router,
    {
        "polite": "polite_response",
        "default": "default_response"
    }
)

builder.add_edge("polite_response", END)
builder.add_edge("default_response", END)

app = builder.compile()

if __name__ == "__main__":
    # Test 1: Polite path
    print("\nTest 1: Message contains 'Hello'")
    res1 = app.invoke({"input": "Hello, how are you?"})
    print("Result:", res1["output"])

    # Save graph as PNG
    saveGraph(app, "conditional_routing.png")
