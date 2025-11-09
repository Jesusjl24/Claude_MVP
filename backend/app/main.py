"""
Tech Stack Advisor - FastAPI Application

This is the main backend server that:
1. Exposes API endpoints for the frontend
2. Handles user requests
3. Coordinates the AI agents
4. Returns recommendations

Run with: uvicorn app.main:app --reload
Access at: http://localhost:8000
API docs: http://localhost:8000/docs
"""

import os
from typing import List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

from app.models.schemas import (
    UserRequest,
    TechStackRecommendation,
    APIResponse,
    TechTool
)
from app.services.orchestrator import get_orchestrator
from app.services.sheets_service import get_sheets_service

# Load environment variables from .env file
load_dotenv()

# ============================================================================
# INITIALIZE FASTAPI APP
# ============================================================================

app = FastAPI(
    title="AI Tech Stack Advisor",
    description="Get personalized tech stack recommendations powered by AI agents",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # Alternative docs
)

# ============================================================================
# CORS CONFIGURATION
# ============================================================================
# CORS = Cross-Origin Resource Sharing
# This allows our frontend (on a different port) to call our backend

allowed_origins = [
    "http://localhost:3000",  # Local development
    "http://127.0.0.1:3000",
    os.getenv("FRONTEND_URL", "http://localhost:3000")
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,  # Which domains can call our API
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

# ============================================================================
# STARTUP EVENT
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """
    Run when the server starts.

    This initializes our agents and connections before accepting requests.
    Think of it as "warming up" the system.
    """
    print("\n" + "="*60)
    print("🚀 TECH STACK ADVISOR - Starting Up")
    print("="*60)

    # Check for required environment variables
    required_vars = ["ANTHROPIC_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        print(f"⚠️  WARNING: Missing environment variables: {', '.join(missing_vars)}")
        print("Some features may not work. Please check your .env file.")
    else:
        print("✅ Environment variables loaded")

    # Initialize the orchestrator (which initializes all agents)
    try:
        orchestrator = get_orchestrator()
        print("✅ AI agents initialized and ready")
    except Exception as e:
        print(f"⚠️  Warning: Could not initialize agents: {e}")

    # Test Google Sheets connection (optional - won't crash if it fails)
    try:
        sheets_service = get_sheets_service()
        tools = sheets_service.get_all_tools()
        print(f"✅ Connected to Google Sheets ({len(tools)} tools loaded)")
    except Exception as e:
        print(f"⚠️  Warning: Could not connect to Google Sheets: {e}")
        print("   The app will still work, but tools database may be empty.")

    print("="*60)
    print("✅ Server ready! Visit http://localhost:8000/docs for API documentation")
    print("="*60 + "\n")


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """
    Root endpoint - simple health check.

    Returns basic info about the API.
    """
    return {
        "message": "AI Tech Stack Advisor API",
        "version": "1.0.0",
        "status": "online",
        "docs": "/docs",
        "endpoints": {
            "get_recommendation": "POST /api/recommend",
            "get_tools": "GET /api/tools",
            "health_check": "GET /api/health"
        }
    }


@app.get("/api/health")
async def health_check():
    """
    Health check endpoint.

    Verifies that:
    - Server is running
    - Agents are initialized
    - Database connection works
    """
    health_status = {
        "status": "healthy",
        "agents": "unknown",
        "database": "unknown"
    }

    # Check agents
    try:
        orchestrator = get_orchestrator()
        agent_status = orchestrator.get_agent_status()
        health_status["agents"] = "online"
        health_status["agent_details"] = agent_status
    except Exception as e:
        health_status["agents"] = f"error: {str(e)}"
        health_status["status"] = "degraded"

    # Check database
    try:
        sheets_service = get_sheets_service()
        tools_count = len(sheets_service.get_all_tools())
        health_status["database"] = f"online ({tools_count} tools)"
    except Exception as e:
        health_status["database"] = f"error: {str(e)}"
        health_status["status"] = "degraded"

    return health_status


@app.get("/api/tools", response_model=List[TechTool])
async def get_tools():
    """
    Get all tools from the database.

    This is useful for:
    - Frontend to display available tools
    - Debugging
    - Verifying database connection

    Returns:
        List of all TechTool objects
    """
    try:
        sheets_service = get_sheets_service()
        tools = sheets_service.get_all_tools()

        if not tools:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database is empty or connection failed"
            )

        return tools

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching tools: {str(e)}"
        )


@app.post("/api/recommend", response_model=APIResponse)
async def get_recommendation(user_request: UserRequest):
    """
    Main recommendation endpoint.

    This is where the magic happens!

    Flow:
    1. Receive user's product idea and skill assessment
    2. Validate the input
    3. Pass to orchestrator
    4. Orchestrator runs all 4 agents
    5. Return comprehensive recommendation

    Args:
        user_request: UserRequest with product_idea and skill_assessment

    Returns:
        APIResponse with TechStackRecommendation

    Example request body:
    {
        "skill_assessment": {
            "programming_experience": "beginner",
            "web_dev_experience": "none",
            "budget_comfort": "free-only",
            "time_to_build": "1-month",
            "learning_preference": "video-tutorials"
        },
        "product_idea": {
            "description": "I want to build a food delivery app...",
            "target_platform": "mobile"
        }
    }
    """
    try:
        print("\n" + "="*60)
        print("📨 Received recommendation request")
        print("="*60)

        # Get the orchestrator
        orchestrator = get_orchestrator()

        # Process the request through all agents
        recommendation = orchestrator.process_request(user_request)

        # Return success response
        return APIResponse(
            success=True,
            message="Recommendation generated successfully",
            data=recommendation,
            error=None
        )

    except Exception as e:
        print(f"❌ Error generating recommendation: {e}")

        # Return error response
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "message": "Failed to generate recommendation",
                "data": None,
                "error": str(e)
            }
        )


@app.get("/api/tools/search")
async def search_tools(keywords: str):
    """
    Search for tools by keywords.

    Example: /api/tools/search?keywords=mobile,app,firebase

    Args:
        keywords: Comma-separated keywords

    Returns:
        List of matching tools
    """
    try:
        sheets_service = get_sheets_service()
        keyword_list = [k.strip() for k in keywords.split(",")]

        matching_tools = sheets_service.search_tools(keyword_list)

        return {
            "keywords": keyword_list,
            "results": matching_tools,
            "count": len(matching_tools)
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching tools: {str(e)}"
        )


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler."""
    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "message": "Endpoint not found",
            "error": "The requested endpoint does not exist",
            "available_endpoints": ["/", "/api/recommend", "/api/tools", "/api/health"]
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Custom 500 handler."""
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "error": str(exc)
        }
    )


# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    # Get configuration from environment
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))
    debug = os.getenv("DEBUG", "True").lower() == "true"

    # Start server
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=debug  # Auto-reload on code changes (dev only)
    )
