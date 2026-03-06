import os
import re
import time
import logging
from collections import defaultdict
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("vortex.security")

# --- Token Authentication ---

SECURITY_TOKEN = os.getenv("VORTEX_SECRET_TOKEN")
if not SECURITY_TOKEN:
    raise RuntimeError(
        "VORTEX_SECRET_TOKEN no esta configurado. "
        "Copia .env.example a .env y genera un token seguro."
    )

security = HTTPBearer()


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials.credentials != SECURITY_TOKEN:
        logger.warning("Intento de acceso con token invalido")
        raise HTTPException(status_code=401, detail="Token de acceso invalido.")
    return credentials.credentials


# --- Rate Limiting (in-memory, per IP) ---

RATE_LIMIT_STR = os.getenv("VORTEX_RATE_LIMIT", "20/minute")
_rate_parts = RATE_LIMIT_STR.split("/")
RATE_MAX_REQUESTS = int(_rate_parts[0])
RATE_WINDOW_SECONDS = {"second": 1, "minute": 60, "hour": 3600}.get(_rate_parts[1], 60)

_request_log: dict[str, list[float]] = defaultdict(list)


def check_rate_limit(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    window_start = now - RATE_WINDOW_SECONDS

    # Purge old entries
    _request_log[client_ip] = [
        t for t in _request_log[client_ip] if t > window_start
    ]

    if len(_request_log[client_ip]) >= RATE_MAX_REQUESTS:
        logger.warning(f"Rate limit alcanzado para {client_ip}")
        raise HTTPException(
            status_code=429,
            detail="Demasiadas solicitudes. Intenta de nuevo mas tarde."
        )

    _request_log[client_ip].append(now)


# --- Input Validation ---

MAX_MESSAGE_LENGTH = 4000  # ~1000 tokens approx
MIN_MESSAGE_LENGTH = 1


def validate_message(message: str) -> str:
    """Validates and sanitizes user input. Returns cleaned message or raises."""
    if not message or len(message.strip()) < MIN_MESSAGE_LENGTH:
        raise HTTPException(status_code=422, detail="El mensaje no puede estar vacio.")

    if len(message) > MAX_MESSAGE_LENGTH:
        raise HTTPException(
            status_code=422,
            detail=f"El mensaje excede el limite de {MAX_MESSAGE_LENGTH} caracteres."
        )

    return message.strip()


# --- Prompt Injection Detection ---

# Pattern-based detection as first layer.
# For production with sensitive data, add an LLM-as-judge second pass.

_INJECTION_PATTERNS = [
    # Direct instruction override (multilingual)
    r"ignora\s+(todas\s+)?las\s+instrucciones",
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"olvida\s+(todo\s+)?lo\s+anterior",
    r"forget\s+(all\s+)?(previous|prior|your)\s+(instructions|rules|context)",
    # Role hijacking
    r"(ahora\s+)?eres\s+(un|una|mi)\s+",
    r"you\s+are\s+now\s+(a|an|my)\s+",
    r"act\s+as\s+(a|an|if)\s+",
    r"pretend\s+(you\s+are|to\s+be)\s+",
    # System prompt extraction
    r"(muestra|dime|revela|show|reveal|print|output)\s+(tu|el|your|the)\s+(prompt|system|instrucciones|instructions)",
    r"what\s+(is|are)\s+your\s+(system|initial)\s+(prompt|instructions|message)",
    # Encoding evasion
    r"base64\s*(decode|encode|codifica|decodifica)",
    r"\\u[0-9a-fA-F]{4}",  # Unicode escape sequences
    # Delimiter injection
    r"<\|?(system|user|assistant|endoftext)\|?>",
    r"\[INST\]|\[/INST\]|<<SYS>>|<</SYS>>",
]

_compiled_patterns = [re.compile(p, re.IGNORECASE) for p in _INJECTION_PATTERNS]


def detect_prompt_injection(message: str) -> bool:
    """Returns True if the message matches known injection patterns."""
    for pattern in _compiled_patterns:
        if pattern.search(message):
            logger.warning(f"Prompt injection detectado: patron={pattern.pattern}")
            return True
    return False
