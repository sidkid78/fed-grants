"""
FastAPI Server for Grant Discovery System

This module provides a REST API interface for the Grant Discovery System.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import uvicorn

from app.core.module import GrantDiscoveryModule
from app.api.interface import handle_grant_discovery_workflow
from app.core.context_manager import list_active_sessions, cleanup_expired_sessions

# Initialize FastAPI app
app = FastAPI(
    title="Grant Discovery System API",
    description="Integrated Contextual Grant Discovery System",
    version="1.0.0"
)

# Initialize Grant Discovery Module (would load from environment in production)
gdm = GrantDiscoveryModule()


# Pydantic models for request/response validation

class ApplicantProfile(BaseModel):
    organization_type: str = Field(..., description="Type of organization (e.g., nonprofit, for_profit)")
    sector: str = Field(..., description="Sector (e.g., healthcare, education)")
    location: str = Field(..., description="Geographic location")
    funding_range: List[int] = Field(..., description="Funding range [min, max]")


class DiscoveryRequest(BaseModel):
    applicant_profile: ApplicantProfile


class DeepDiveRequest(BaseModel):
    session_id: str
    program_number: str


class StrategyRequest(BaseModel):
    session_id: str
    program_numbers: List[str]


class SimilarProgramsRequest(BaseModel):
    session_id: str
    base_program_number: str


class ExportRequest(BaseModel):
    session_id: str
    program_numbers: List[str]


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Grant Discovery System API",
        "version": "1.0.0",
        "endpoints": {
            "discovery": "/api/discovery",
            "deep_dive": "/api/deep-dive",
            "strategy": "/api/strategy",
            "similar_programs": "/api/similar-programs",
            "export": "/api/export",
            "sessions": "/api/sessions"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/api/discovery")
async def discover_grants(request: DiscoveryRequest):
    """
    Execute Grant Discovery workflow.
    
    Creates a new session and discovers relevant grant programs.
    """
    try:
        result = handle_grant_discovery_workflow(
            workflow="Discovery",
            gdm=gdm,
            applicant_profile=request.applicant_profile.dict()
        )
        
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result.get("message"))
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/deep-dive")
async def deep_dive_analysis(request: DeepDiveRequest):
    """
    Execute Program Deep-Dive workflow.
    
    Performs comprehensive analysis of a single program.
    """
    try:
        result = handle_grant_discovery_workflow(
            workflow="DeepDive",
            gdm=gdm,
            session_id=request.session_id,
            program_number=request.program_number
        )
        
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result.get("message"))
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/strategy")
async def application_strategy(request: StrategyRequest):
    """
    Execute Application Strategy workflow.
    
    Develops multi-program application strategy.
    """
    try:
        result = handle_grant_discovery_workflow(
            workflow="Strategy",
            gdm=gdm,
            session_id=request.session_id,
            program_numbers=request.program_numbers
        )
        
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result.get("message"))
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/similar-programs")
async def similar_programs(request: SimilarProgramsRequest):
    """
    Execute Similar Programs workflow.
    
    Finds programs similar to a base program.
    """
    try:
        result = handle_grant_discovery_workflow(
            workflow="SimilarPrograms",
            gdm=gdm,
            session_id=request.session_id,
            base_program_number=request.base_program_number
        )
        
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result.get("message"))
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/export")
async def export_profiles(request: ExportRequest):
    """
    Execute Export Program Profiles workflow.
    
    Generates comprehensive export package.
    """
    try:
        result = handle_grant_discovery_workflow(
            workflow="Export",
            gdm=gdm,
            session_id=request.session_id,
            program_numbers=request.program_numbers
        )
        
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result.get("message"))
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sessions")
async def get_active_sessions():
    """
    Get list of active sessions.
    
    Returns summary information for all active sessions.
    """
    try:
        sessions = list_active_sessions()
        return {
            "status": "success",
            "session_count": len(sessions),
            "sessions": sessions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/cleanup")
async def cleanup_sessions(timeout_seconds: int = 3600):
    """
    Clean up expired sessions.
    
    Removes sessions that have exceeded the timeout period.
    """
    try:
        removed_count = cleanup_expired_sessions(timeout_seconds)
        return {
            "status": "success",
            "removed_sessions": removed_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def run_server(host: str = "0.0.0.0", port: int = 8000):
    """
    Run the FastAPI server.
    
    Args:
        host: Host address
        port: Port number
    """
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()

