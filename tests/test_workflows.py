"""
Integration tests for workflows
"""

import pytest
import pandas as pd
from app.core.module import GrantDiscoveryModule
from app.workflows.discovery import execute_grant_discovery
from app.workflows.deep_dive import execute_deep_dive


@pytest.fixture
def sample_dataset():
    """Create sample dataset for testing."""
    data = {
        'program_number': ['10.001', '10.002', '10.003'],
        'program_title': ['Health Program', 'Education Program', 'Environment Program'],
        'department': ['HHS', 'Education', 'EPA'],
        'description': [
            'healthcare services for underserved communities',
            'STEM education for schools',
            'conservation and climate action'
        ],
        'objectives': ['Improve health access', 'Enhance learning', 'Protect environment'],
        'eligibility': ['nonprofit', 'educational institutions', 'nonprofit organizations'],
        'application_process': ['moderate', 'complex', 'detailed'],
        'requirements': ['community needs', 'STEM focus', 'environmental impact'],
        'deadline_info': ['Annual in March', 'Rolling', 'Quarterly'],
        'location_focus': ['National', 'National', 'National'],
        'min_funding': [500000, 100000, 250000],
        'max_funding': [2000000, 500000, 1000000],
        'is_active': [True, True, True],
        'awards_made': [50, 75, 30],
        'applications_received': [200, 300, 150]
    }
    return pd.DataFrame(data)


@pytest.fixture
def grant_module(sample_dataset):
    """Create GrantDiscoveryModule with sample data."""
    return GrantDiscoveryModule(dataset=sample_dataset)


def test_discovery_workflow(grant_module):
    """Test the discovery workflow."""
    applicant_profile = {
        "organization_type": "nonprofit",
        "sector": "healthcare",
        "location": "California",
        "funding_range": [500000, 2000000]
    }
    
    result = execute_grant_discovery(applicant_profile, grant_module)
    
    assert result["status"] == "success"
    assert "session_id" in result
    assert len(result["discovery_results"]) > 0
    assert "next_steps" in result


def test_deep_dive_workflow(grant_module):
    """Test the deep-dive workflow."""
    # First, create a discovery session
    applicant_profile = {
        "organization_type": "nonprofit",
        "sector": "healthcare",
        "location": "California",
        "funding_range": [500000, 2000000]
    }
    
    discovery_result = execute_grant_discovery(applicant_profile, grant_module)
    session_id = discovery_result["session_id"]
    
    # Now perform deep dive
    result = execute_deep_dive(session_id, "10.001", grant_module)
    
    assert result["status"] == "success"
    assert result["session_id"] == session_id
    assert "analysis" in result
    assert result["analysis"]["program_number"] == "10.001"


def test_deep_dive_caching(grant_module):
    """Test that deep-dive caching works."""
    applicant_profile = {
        "organization_type": "nonprofit",
        "sector": "healthcare",
        "location": "California",
        "funding_range": [500000, 2000000]
    }
    
    discovery_result = execute_grant_discovery(applicant_profile, grant_module)
    session_id = discovery_result["session_id"]
    
    # First deep dive
    result1 = execute_deep_dive(session_id, "10.001", grant_module)
    assert result1["cached"] is False
    
    # Second deep dive (should be cached)
    result2 = execute_deep_dive(session_id, "10.001", grant_module)
    assert result2["cached"] is True

