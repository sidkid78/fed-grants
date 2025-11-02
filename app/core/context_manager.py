"""
Context Management System

This module provides the session management infrastructure for maintaining
and retrieving user contexts across workflow executions.
"""

import uuid
from typing import Dict, Optional
from datetime import datetime, timedelta

from app.models.context import GrantDiscoveryContext, Profile


# Global in-memory session store
# Maps session_id -> GrantDiscoveryContext
# Note: For production, replace with Redis or database
_active_contexts: Dict[str, GrantDiscoveryContext] = {}

# Session timeout configuration (in seconds)
SESSION_TIMEOUT = 3600  # 1 hour


def generate_session_id() -> str:
    """
    Generate a unique session identifier.
    
    Returns:
        A UUID-based session ID string
    """
    return str(uuid.uuid4())


def create_context(applicant_profile: Profile) -> GrantDiscoveryContext:
    """
    Create a new GrantDiscoveryContext with a unique session ID.
    
    Args:
        applicant_profile: The applicant's organizational profile
        
    Returns:
        A new GrantDiscoveryContext instance
    """
    session_id = generate_session_id()
    context = GrantDiscoveryContext(
        session_id=session_id,
        applicant_profile=applicant_profile
    )
    
    # Store in the global context dictionary
    _active_contexts[session_id] = context
    
    return context


def get_context(session_id: str) -> Optional[GrantDiscoveryContext]:
    """
    Retrieve an existing context by session ID.
    
    Args:
        session_id: The unique session identifier
        
    Returns:
        The GrantDiscoveryContext if found, None otherwise
    """
    return _active_contexts.get(session_id)


def update_context(context: GrantDiscoveryContext) -> None:
    """
    Update an existing context in the session store.
    
    Args:
        context: The updated GrantDiscoveryContext instance
    """
    context.update_timestamp()
    _active_contexts[context.session_id] = context


def delete_context(session_id: str) -> bool:
    """
    Remove a context from the session store.
    
    Args:
        session_id: The unique session identifier
        
    Returns:
        True if context was deleted, False if not found
    """
    if session_id in _active_contexts:
        del _active_contexts[session_id]
        return True
    return False


def list_active_sessions() -> Dict[str, Dict[str, any]]:
    """
    Get a summary of all active sessions.
    
    Returns:
        Dictionary mapping session IDs to session summaries
    """
    return {
        session_id: context.get_workflow_summary()
        for session_id, context in _active_contexts.items()
    }


def cleanup_expired_sessions(timeout_seconds: int = SESSION_TIMEOUT) -> int:
    """
    Remove sessions that have exceeded the timeout period.
    
    Args:
        timeout_seconds: Maximum age of a session in seconds
        
    Returns:
        Number of sessions removed
    """
    now = datetime.utcnow()
    expired_sessions = []
    
    for session_id, context in _active_contexts.items():
        last_updated = datetime.fromisoformat(context.last_updated)
        age = (now - last_updated).total_seconds()
        
        if age > timeout_seconds:
            expired_sessions.append(session_id)
    
    for session_id in expired_sessions:
        delete_context(session_id)
    
    return len(expired_sessions)


def get_or_create_context(
    session_id: Optional[str] = None,
    applicant_profile: Optional[Profile] = None
) -> GrantDiscoveryContext:
    """
    Get an existing context or create a new one.
    
    Args:
        session_id: Optional existing session ID
        applicant_profile: Required for new context creation
        
    Returns:
        The retrieved or newly created GrantDiscoveryContext
        
    Raises:
        ValueError: If creating new context without profile or if session not found
    """
    if session_id:
        context = get_context(session_id)
        if context is None:
            raise ValueError(f"Session ID '{session_id}' not found")
        return context
    else:
        if applicant_profile is None:
            raise ValueError("applicant_profile required for new context creation")
        return create_context(applicant_profile)


def export_context(session_id: str) -> Optional[Dict[str, any]]:
    """
    Export a context as a dictionary for serialization.
    
    Args:
        session_id: The unique session identifier
        
    Returns:
        Dictionary representation of the context or None if not found
    """
    context = get_context(session_id)
    if context is None:
        return None
    
    return {
        "session_id": context.session_id,
        "applicant_profile": context.applicant_profile,
        "discovery_results": context.discovery_results,
        "analyzed_programs": context.analyzed_programs,
        "workflow_history": context.workflow_history,
        "last_updated": context.last_updated
    }


def import_context(context_data: Dict[str, any]) -> GrantDiscoveryContext:
    """
    Import a context from a dictionary representation.
    
    Args:
        context_data: Dictionary containing context data
        
    Returns:
        A new GrantDiscoveryContext instance
    """
    context = GrantDiscoveryContext(
        session_id=context_data["session_id"],
        applicant_profile=context_data.get("applicant_profile", {}),
        discovery_results=context_data.get("discovery_results", []),
        analyzed_programs=context_data.get("analyzed_programs", {}),
        workflow_history=context_data.get("workflow_history", []),
        last_updated=context_data.get("last_updated", datetime.utcnow().isoformat())
    )
    
    _active_contexts[context.session_id] = context
    return context


# Context manager for use with 'with' statement
class ContextSession:
    """
    Context manager for automatic context persistence.
    
    Usage:
        with ContextSession(session_id) as context:
            # Work with context
            context.add_workflow_entry(...)
        # Context is automatically updated
    """
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.context = None
    
    def __enter__(self) -> GrantDiscoveryContext:
        self.context = get_context(self.session_id)
        if self.context is None:
            raise ValueError(f"Session ID '{self.session_id}' not found")
        return self.context
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.context and exc_type is None:
            update_context(self.context)
        return False

