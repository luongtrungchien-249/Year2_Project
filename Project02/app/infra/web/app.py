from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.telemetry import logger
from app.infra.web.dependencies import _tool_registry
from app.infra.web.routes.agent import router as agent_router
from app.infra.web.routes.config import router as config_router

# Root Directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
STATIC_DIR = Path(__file__).resolve().parent / "static"

# Ensure directories exist
TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
STATIC_DIR.mkdir(parents=True, exist_ok=True)
(BASE_DIR / "storage" / "sandbox").mkdir(parents=True, exist_ok=True)

# Initialize FastAPI Application
app = FastAPI(
    title="AI Agent Enterprise Platform",
    description="Clean Architecture Async AI Agent Engine with Native Tool Calling & Isolated Sandboxing",
    version="2.0.0",
    debug=settings.DEBUG
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup Templates & Static
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Include API Routers
app.include_router(agent_router)
app.include_router(config_router)

@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    """
    Renders the Agent Control Console Web UI.
    """
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "AI Agent Enterprise Console", "env": settings.ENVIRONMENT}
    )

@app.get("/healthz")
async def health_check():
    """
    Liveness and Readiness Probe for Kubernetes / Container orchestration.
    """
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "sandbox_path": str(settings.SANDBOX_ROOT_DIR),
        "tools_loaded": [t.name for t in _tool_registry.get_all()]
    }

if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting Production AI Agent Server on http://{settings.HOST}:{settings.PORT}")
    uvicorn.run(
        "app.infra.web.app:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
