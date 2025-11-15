"""
Ellie Backend API - FastAPI Implementation
Backend server for Ellie project with Recall.ai integration and Supabase storage.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
import os
from dotenv import load_dotenv
from contextlib import asynccontextmanager

from src.config import config
from src.routes import api, webhooks

# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for FastAPI"""
    # Startup
    print("\n" + "="*60)
    print("🚀 Ellie Backend Server Starting (FastAPI)")
    print("="*60)
    print(f"📍 Port: {config.port}")
    print(f"🌍 Environment: {config.node_env}")
    print(f"🧪 Test Mode: {'ENABLED' if config.test_mode else 'DISABLED'}")
    print(f"🔗 API: http://localhost:{config.port}")
    print(f"📡 Webhooks: http://localhost:{config.port}/webhooks/recall")
    print("="*60 + "\n")
    yield
    # Shutdown
    print("\n👋 Ellie Backend Server Stopping...")


# Create FastAPI app
app = FastAPI(
    title="Ellie Backend API",
    description="Backend for Ellie project with Recall.ai integration",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(api.router, prefix="/api", tags=["API"])
app.include_router(webhooks.router, prefix="/webhooks", tags=["Webhooks"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Ellie Backend API",
        "version": "1.0.0",
        "testMode": config.test_mode,
        "status": "running",
        "framework": "FastAPI"
    }


@app.get("/health")
@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    print(f"Error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "message": str(exc)}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=config.port,
        reload=True
    )

