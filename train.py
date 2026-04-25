from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    name: str
    message: str
    condition: str
    
def inputDef(state: State):
    return state
    
def greeMorning(state: State):
    state['message'] = 'Hi '+state['name']+' Good morning'
    return state
def greetNight(state: State):
    state['message'] = 'Hi '+state['name']+' Good night'
    return state
def router(state: State):
    if (state['condition'] == 'morning'):
        return 'morning'
    else:
        return 'night'
    
graph = StateGraph(State)
graph.add_node('greetNight', greetNight)
graph.add_node('greetMorning', greeMorning)
graph.add_node('input', inputDef)

graph.add_conditional_edges('input', router, {
    'morning': 'greetMorning',
    'night': 'greetNight'
})
graph.add_edge(START, 'input')
graph.add_edge('greetNight', END)
graph.add_edge('greetMorning', END)

app = graph.compile()
result = app.invoke({ 'name': "Boby", 'condition': "morning"})
print(result['message'])