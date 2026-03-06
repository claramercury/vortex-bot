from langgraph.graph import START, END, StateGraph
from core.state import AgentState
from agents.architect import architect_node
from agents.reviewer import review_node
from core.router import router_node
from langchain_google_vertexai import ChatVertexAI
from core.config import PROJECT_ID, LOCATION, DEFAULT_MODEL

# Placeholder for the General Agent Node
def general_node(state: AgentState):
    llm = ChatVertexAI(
        model_name=DEFAULT_MODEL,
        project=PROJECT_ID,
        location=LOCATION
    )
    # Simple pass-through for general chat
    response = llm.invoke(state["messages"])
    return {"messages": [response], "current_agent": "general"}

def build_graph():
    builder = StateGraph(AgentState)
    
    # Add nodes
    builder.add_node("architect", architect_node)
    builder.add_node("reviewer", review_node)
    builder.add_node("general", general_node)
    
    # Add router logic
    builder.add_conditional_edges(
        START,
        router_node
    )
    
    # All agent nodes end after answering (for a simple request-reply loop)
    # They can be modified later to talk to each other if necessary
    builder.add_edge("architect", END)
    builder.add_edge("reviewer", END)
    builder.add_edge("general", END)
    
    return builder.compile()

# Singleton instance of the graph
vortex_graph = build_graph()
