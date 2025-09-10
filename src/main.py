from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from .modules.agent import router as agent_router
import logging
from typing import Dict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI application instance
app = FastAPI(
    title="Helalem API",
    description="A FastAPI application with modular router structure",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency injection for global services
class AppConfig:
    """Global application configuration"""
    def __init__(self):
        self.app_name = "Helalem API"
        self.version = "1.0.0"
        self.environment = "development"

def get_app_config() -> AppConfig:
    """Dependency injection for app configuration"""
    return AppConfig()

# Include routers
app.include_router(agent_router)

# Root endpoint
@app.get("/")
async def root(config: AppConfig = Depends(get_app_config)) -> Dict[str, str]:
    """
    Root endpoint for the API
    """
    logger.info("Root endpoint accessed")
    return {
        "message": f"Welcome to {config.app_name}",
        "version": config.version,
        "environment": config.environment,
        "docs": "/docs",
        "agent_endpoints": "/agent"
    }

# Health check endpoint
@app.get("/health")
async def health_check() -> Dict[str, str]:
    """
    Health check endpoint
    """
    logger.info("Health check endpoint accessed")
    return {
        "status": "healthy",
        "service": "helalem-api"
    }

# if __name__ == "__main__":
#     import uvicorn
    
#     # Run the application
#     logger.info("Starting server with uvicorn...")
#     uvicorn.run(
#         "main:app",
#         host="0.0.0.0",
#         port=8000,
#         reload=True,
#         log_level="info"
#     )