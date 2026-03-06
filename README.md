# Vortex Bot — Lattix Studio

Sistema multi-agente con enrutamiento inteligente para el estudio indie Lattix.
Backend en FastAPI + LangGraph, frontend en Next.js, modelo base Gemini Enterprise via Vertex AI.

## Arquitectura

```
Usuario (UI) --> [Auth + Rate Limit] --> Router (Gemini Flash)
                                            |
                    +-----------------------+-----------------------+
                    |                       |                       |
              Architect              Reviewer (QA)              General
           (Gemini Pro)            (Gemini Flash)            (Gemini Pro)
         Diseno de sistemas     Auditoria de codigo        Chat general
         Infra y pipelines      Seguridad y buenas         Asistente base
                                  practicas
```

### Flujo de una peticion

1. El frontend envia mensaje + session_id + agente objetivo (o `auto`)
2. Middleware valida: token Bearer, rate limit por IP, longitud de mensaje
3. Capa de seguridad 1: deteccion de prompt injection por patrones regex
4. Capa de seguridad 2: LLM-as-judge (Gemini Flash clasifica si el mensaje es una inyeccion)
5. RBAC verifica que el rol de la sesion tiene acceso al agente solicitado
6. Si el modo es `auto`, el Router clasifica el intent y elige agente (respetando RBAC)
7. El agente elegido procesa el mensaje y responde
8. Todo queda registrado en logs con rotacion

## Estructura del proyecto

```
vortex_bot/
  main.py                  # FastAPI app, endpoints, integracion de middleware
  core/
    config.py              # Variables de entorno, modelos de Vertex AI
    graph.py               # StateGraph de LangGraph (nodos + edges)
    router.py              # Router inteligente con fallback RBAC
    state.py               # Tipado del estado (AgentState)
  agents/
    architect.py           # Agente Arquitecto (diseno de sistemas)
    reviewer.py            # Agente Revisor QA (seguridad y codigo)
  security/
    middleware.py           # Auth, rate limiting, validacion, deteccion regex
    rbac.py                # Control de acceso por roles (admin/senior/junior)
    guardrails.py          # LLM-as-judge para prompt injection avanzada
    logging_config.py      # Logging estructurado con rotacion de ficheros
  ui/
    src/app/page.tsx       # Interfaz de chat (Next.js + Tailwind)
  logs/                    # Generado en runtime, no se commitea
  .env.example             # Plantilla de variables de entorno
  .gitignore
```

## Seguridad implementada

| Capa | Descripcion |
|------|-------------|
| Autenticacion | Bearer token obligatorio (falla sin .env) |
| Rate limiting | Por IP, configurable (default: 20/min) |
| Validacion de input | Longitud maxima 4000 chars, sanitizacion |
| Prompt injection L1 | 15+ patrones regex multilingues (ES/EN) |
| Prompt injection L2 | LLM-as-judge con Gemini Flash, temperatura 0 |
| RBAC | 3 roles: admin (todo), senior (todos los agentes), junior (solo general) |
| CORS | Origenes restringidos por configuracion |
| Error handling | Errores internos no se exponen al usuario |
| Logging forense | Ficheros separados: operaciones y seguridad, rotacion 5MB x 5 |
| Secretos | Todo via .env, nada hardcodeado, .gitignore protege credenciales |

## Configuracion

```bash
# 1. Clonar y entrar
cd C:\lattix\vortex_bot

# 2. Copiar plantilla de entorno
cp .env.example .env

# 3. Editar .env con tus valores reales:
#    - GOOGLE_CLOUD_PROJECT
#    - GOOGLE_APPLICATION_CREDENTIALS
#    - VORTEX_SECRET_TOKEN (genera uno con: python -c "import secrets; print(secrets.token_urlsafe(32))")
#    - VORTEX_RBAC_MAP (mapea session_ids a roles)

# 4. Activar venv e instalar dependencias
python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn langchain-google-vertexai langgraph pydantic python-dotenv

# 5. Levantar backend
python main.py

# 6. Frontend (en otra terminal)
cd ui
cp .env.example .env.local
# Editar NEXT_PUBLIC_VORTEX_TOKEN
npm install
npm run dev
```

## Roles RBAC

Configuracion via `VORTEX_RBAC_MAP` en `.env`:

```
VORTEX_RBAC_MAP=clara:admin,alonso:senior,intern-01:junior
VORTEX_DEFAULT_ROLE=junior
```

| Rol | Agentes permitidos | Caso de uso |
|-----|--------------------|-------------|
| admin | architect, reviewer, general | Direccion del estudio |
| senior | architect, reviewer, general | Desarrolladores y disenadores |
| junior | general | Becarios, pruebas, acceso limitado |

## Notas para revision

- El endpoint `/chat` requiere autenticacion. Sin token valido devuelve 401.
- Swagger/ReDoc estan desactivados en produccion (`docs_url=None`).
- El host por defecto es `127.0.0.1` (solo local). Para exponerlo, usar un reverse proxy.
- Los logs se crean en `logs/` al primer arranque. El directorio no se commitea.
- Las dependencias del venv no se incluyen en el repositorio.

## Stack

- **Backend**: Python 3.14, FastAPI, LangGraph, LangChain, Vertex AI
- **Frontend**: Next.js 14, React 18, Tailwind CSS, Lucide icons
- **Modelo**: Gemini 2.0 Flash / Flash Lite via Google Cloud Vertex AI
- **Seguridad**: RBAC, rate limiting, prompt injection detection (regex + LLM)

## Equipo

Desarrollado dentro del proyecto Lattix por el equipo de IA del estudio.
