"""
Role-Based Access Control (RBAC) for Vortex Bot.

Roles:
  - admin: full access to all agents + config
  - senior: access to all agents
  - junior: access to general agent only

Sessions are mapped to roles via VORTEX_RBAC_MAP in .env.
Format: session_id:role,session_id:role
Example: clara:admin,alonso:senior,intern-01:junior
"""

import os
import logging
from fastapi import HTTPException
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("vortex.rbac")

ROLE_HIERARCHY = {
    "admin": {"architect", "reviewer", "general"},
    "senior": {"architect", "reviewer", "general"},
    "junior": {"general"},
}

DEFAULT_ROLE = os.getenv("VORTEX_DEFAULT_ROLE", "junior")

_rbac_map: dict[str, str] = {}
_raw = os.getenv("VORTEX_RBAC_MAP", "")
for entry in _raw.split(","):
    entry = entry.strip()
    if ":" in entry:
        sid, role = entry.split(":", 1)
        _rbac_map[sid.strip()] = role.strip()


def get_role(session_id: str) -> str:
    return _rbac_map.get(session_id, DEFAULT_ROLE)


def check_agent_access(session_id: str, target_agent: str) -> str:
    """
    Validates that the session's role can access the requested agent.
    For 'auto' routing, returns the role so the router can filter.
    Raises 403 if access denied.
    """
    role = get_role(session_id)
    allowed = ROLE_HIERARCHY.get(role, ROLE_HIERARCHY["junior"])

    if target_agent == "auto":
        return role

    if target_agent not in allowed:
        logger.warning(
            f"Acceso denegado | session={session_id} role={role} agent={target_agent}"
        )
        raise HTTPException(
            status_code=403,
            detail=f"Tu rol ({role}) no tiene acceso al agente {target_agent}.",
        )

    return role
