import os
import logging
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import uvicorn
from langchain_core.messages import HumanMessage
from core.graph import vortex_graph
from security.logging_config import setup_logging
from security.middleware import (
    verify_token,
    check_rate_limit,
    validate_message,
    detect_prompt_injection,
)
from security.rbac import check_agent_access, get_role, ROLE_HIERARCHY
from security.guardrails import llm_judge_injection

load_dotenv()
setup_logging()

logger = logging.getLogger("vortex.api")

app = FastAPI(
    title="Vortex Core API",
    description="Multi-agent routing API para Lattix Studio",
    docs_url=None,
    redoc_url=None,
)

# --- CORS ---
ALLOWED_ORIGINS = os.getenv("VORTEX_ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["Authorization", "Content-Type"],
)


# --- Models ---
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: str = Field(..., min_length=1, max_length=64)
    target_agent: str = "auto"


class ChatResponse(BaseModel):
    response: str
    agent_used: str
    role: str = ""


# --- Endpoints ---
@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    _token: str = Depends(verify_token),
    _req: Request = None,
):
    check_rate_limit(_req)

    message = validate_message(request.message)

    # RBAC: verify session has access to requested agent
    role = check_agent_access(request.session_id, request.target_agent)

    # Security layer 1: regex patterns
    if detect_prompt_injection(message):
        logger.warning(
            f"Prompt injection bloqueado (regex) | session={request.session_id}"
        )
        return ChatResponse(
            response="Tu mensaje ha sido bloqueado por el sistema de seguridad.",
            agent_used="security",
            role=role,
        )

    # Security layer 2: LLM-as-judge (for messages that passed regex)
    verdict = llm_judge_injection(message)
    if verdict and verdict.is_injection:
        logger.warning(
            f"Prompt injection bloqueado (LLM judge) | "
            f"session={request.session_id} reason={verdict.reason}"
        )
        return ChatResponse(
            response="Tu mensaje ha sido bloqueado por el sistema de seguridad.",
            agent_used="security",
            role=role,
        )

    if request.target_agent not in ("auto", "architect", "reviewer", "general"):
        return ChatResponse(
            response="Agente no reconocido.",
            agent_used="error",
            role=role,
        )

    # For auto-routing with junior role, restrict to allowed agents
    target = request.target_agent
    allowed_agents = ROLE_HIERARCHY.get(role, {"general"})

    initial_state = {
        "messages": [HumanMessage(content=message)],
        "context": {
            "session_id": request.session_id,
            "target_agent": target,
            "role": role,
            "allowed_agents": list(allowed_agents),
        },
    }

    try:
        result = vortex_graph.invoke(initial_state)
        final_message = result["messages"][-1].content
        agent_used = result.get("current_agent", "unknown")

        logger.info(
            f"Respuesta OK | session={request.session_id} "
            f"role={role} agent={agent_used}"
        )

        return ChatResponse(
            response=final_message, agent_used=agent_used, role=role
        )

    except Exception:
        logger.exception("Error procesando solicitud en Vortex Core")
        return ChatResponse(
            response="Ha ocurrido un error interno. Contacta al administrador.",
            agent_used="error",
            role=role,
        )


@app.get("/health")
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
