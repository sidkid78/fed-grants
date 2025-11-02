"""
Main entry point for the Grant Discovery System

Run this file to start the FastAPI server.
"""

from app.api.server import run_server

if __name__ == "__main__":
    print("Starting Grant Discovery System API Server...")
    print("API Documentation will be available at: http://localhost:8000/docs")
    run_server()

