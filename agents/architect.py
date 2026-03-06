from langchain_google_vertexai import ChatVertexAI
from langchain_core.prompts import ChatPromptTemplate
from core.config import PROJECT_ID, LOCATION, DEFAULT_MODEL
from core.state import AgentState

def create_architect_agent():
    llm = ChatVertexAI(
        model_name=DEFAULT_MODEL,
        project=PROJECT_ID,
        location=LOCATION
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Eres Vortex Arquitecto, un agente senior experto en diseño de software, pipelines de datos y arquitecturas cloud/on-premise. Tu tarea es ayudar a un estudio indie a diseñar sistemas robustos y escalables."),
        ("messages", "{messages}")
    ])
    
    return prompt | llm

def architect_node(state: AgentState):
    agent = create_architect_agent()
    # In a real scenario we'd pass the messages through the chain
    response = agent.invoke({"messages": state["messages"]})
    return {"messages": [response], "current_agent": "architect"}
