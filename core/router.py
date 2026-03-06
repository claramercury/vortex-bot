from typing import Literal
from langchain_google_vertexai import ChatVertexAI
from core.config import PROJECT_ID, LOCATION, FAST_MODEL
from core.state import AgentState
from pydantic import BaseModel, Field


class RouteDecision(BaseModel):
    agent: Literal["architect", "reviewer", "general"] = Field(
        description="The agent to route the user's message to based on intent."
    )


def create_router_agent():
    llm = ChatVertexAI(
        model_name=FAST_MODEL,
        project=PROJECT_ID,
        location=LOCATION,
        temperature=0.0,
    ).with_structured_output(RouteDecision)
    return llm


def router_node(state: AgentState) -> Literal["architect", "reviewer", "general"]:
    """Determines which agent should handle the last message."""
    messages = state["messages"]
    last_message = messages[-1].content if messages else ""
    context = state.get("context", {})

    # Bypass routing if a specific agent was requested
    target = context.get("target_agent", "auto")
    if target in ("architect", "reviewer", "general"):
        return target

    # Auto-routing via LLM
    router = create_router_agent()
    decision = router.invoke([
        ("system",
         "Clasifica el mensaje del usuario. "
         "Elige 'architect' si requiere diseno de sistemas, infraestructura o desarrollo estructurado. "
         "Elige 'reviewer' si pide revisar codigo, buscar fallos o auditoria de seguridad. "
         "Elige 'general' para cualquier otra charla."),
        ("user", last_message),
    ])

    chosen = decision.agent

    # RBAC enforcement: if the chosen agent is not allowed for this role,
    # fall back to 'general'
    allowed = context.get("allowed_agents", ["general"])
    if chosen not in allowed:
        return "general"

    return chosen
