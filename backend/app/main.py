"""
Insurance Claims Processing Agent - FastAPI Application
Main entry point and application configuration.
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import connect_to_mongodb, close_mongodb_connection
from app.routers import claims_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting Insurance Claims Processing Agent...")
    try:
        await connect_to_mongodb()
        logger.info("Database connection established")
    except Exception as e:
        logger.warning(f"Database connection failed: {e}. Running without persistence.")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    await close_mongodb_connection()


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="""
    Autonomous Insurance Claims Processing Agent API
    
    This API provides endpoints for:
    - **Document Processing**: Upload FNOL (First Notice of Loss) documents in PDF or TXT format
    - **Field Extraction**: Automatically extract key fields using AI/LLM
    - **Validation**: Identify missing or inconsistent fields
    - **Routing**: Classify claims and route to appropriate workflow
    
    ## Routing Rules
    
    Claims are routed based on the following priority rules:
    1. **Manual Review**: Missing mandatory fields
    2. **Investigation**: Fraud indicators detected (keywords: fraud, staged, etc.)
    3. **Specialist Queue**: Injury claims
    4. **Fast Track**: Estimated damage < $25,000
    5. **Standard Processing**: Default route
    
    ## Output Format
    
    ```json
    {
        "extractedFields": { ... },
        "missingFields": [],
        "recommendedRoute": "fast_track",
        "reasoning": "..."
    }
    ```
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(claims_router, prefix=settings.api_v1_prefix)


@app.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "api": f"{settings.api_v1_prefix}/claims"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.app_name
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
