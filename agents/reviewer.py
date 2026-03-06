from langchain_google_vertexai import ChatVertexAI
from langchain_core.prompts import ChatPromptTemplate
from core.config import PROJECT_ID, LOCATION, FAST_MODEL
from core.state import AgentState

def create_review_agent():
    llm = ChatVertexAI(
        model_name=FAST_MODEL,
        project=PROJECT_ID,
        location=LOCATION
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Eres Vortex Revisor (QA & Seguridad). Tu objetivo es analizar código, arquitectura y configuraciones para detectar fallos de seguridad, problemas de rendimiento y asegurar que se sigan las mejores prácticas de la industria en un estudio indie."),
        ("messages", "{messages}")
    ])
    
    return prompt | llm

def review_node(state: AgentState):
    agent = create_review_agent()
    response = agent.invoke({"messages": state["messages"]})
    return {"messages": [response], "current_agent": "reviewer"}
