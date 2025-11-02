"""
Unit tests for context management
"""

import pytest
from app.models.context import GrantDiscoveryContext
from app.core.context_manager import (
    create_context,
    get_context,
    update_context,
    delete_context,
    get_or_create_context
)


def test_create_context():
    """Test context creation."""
    profile = {
        "organization_type": "nonprofit",
        "sector": "healthcare",
        "location": "California",
        "funding_range": [50000, 200000]
    }
    
    context = create_context(profile)
    
    assert context.session_id is not None
    assert context.applicant_profile == profile
    assert len(context.discovery_results) == 0
    assert len(context.analyzed_programs) == 0


def test_get_context():
    """Test context retrieval."""
    profile = {"organization_type": "nonprofit"}
    context = create_context(profile)
    
    retrieved = get_context(context.session_id)
    
    assert retrieved is not None
    assert retrieved.session_id == context.session_id
    assert retrieved.applicant_profile == profile


def test_update_context():
    """Test context update."""
    profile = {"organization_type": "nonprofit"}
    context = create_context(profile)
    
    # Add workflow entry
    context.add_workflow_entry("Discovery", "success")
    update_context(context)
    
    retrieved = get_context(context.session_id)
    assert len(retrieved.workflow_history) == 1


def test_delete_context():
    """Test context deletion."""
    profile = {"organization_type": "nonprofit"}
    context = create_context(profile)
    session_id = context.session_id
    
    deleted = delete_context(session_id)
    assert deleted is True
    
    retrieved = get_context(session_id)
    assert retrieved is None


def test_context_workflow_entry():
    """Test adding workflow entries."""
    context = GrantDiscoveryContext(session_id="test-123")
    
    context.add_workflow_entry("Discovery", "success", {"programs_found": 10})
    
    assert len(context.workflow_history) == 1
    assert context.workflow_history[0]["workflow_type"] == "Discovery"
    assert context.workflow_history[0]["status"] == "success"


def test_context_cache_analysis():
    """Test program analysis caching."""
    context = GrantDiscoveryContext(session_id="test-123")
    
    analysis = {
        "program_number": "10.001",
        "complexity": "moderate"
    }
    
    context.cache_program_analysis("10.001", analysis)
    
    cached = context.get_cached_analysis("10.001")
    assert cached is not None
    assert cached["program_number"] == "10.001"


def test_get_top_discoveries():
    """Test getting top discoveries."""
    context = GrantDiscoveryContext(session_id="test-123")
    
    context.discovery_results = [
        {"program_number": "10.001", "relevance_score": 0.9},
        {"program_number": "10.002", "relevance_score": 0.8},
        {"program_number": "10.003", "relevance_score": 0.7}
    ]
    
    top = context.get_top_discoveries(limit=2)
    
    assert len(top) == 2
    assert top[0]["relevance_score"] == 0.9
    assert top[1]["relevance_score"] == 0.8

