"""
Unit tests for scoring and analysis services
"""

import pytest
from app.services.scoring import (
    calculate_relevance_score,
    assess_complexity,
    extract_deadlines,
    calculate_competition_score
)


def test_calculate_relevance_score():
    """Test relevance score calculation."""
    applicant_profile = {
        "organization_type": "nonprofit",
        "sector": "healthcare",
        "location": "California",
        "funding_range": [500000, 2000000]
    }
    
    program_data = {
        "eligibility": "nonprofit organizations",
        "min_funding": 500000,
        "max_funding": 2000000,
        "description": "healthcare services",
        "objectives": "improve health access",
        "location_focus": "National",
        "is_active": True
    }
    
    total_score, component_scores = calculate_relevance_score(
        applicant_profile, program_data
    )
    
    assert 0 <= total_score <= 1
    assert "eligibility_match" in component_scores
    assert "funding_fit" in component_scores
    assert "objective_alignment" in component_scores


def test_assess_complexity():
    """Test complexity assessment."""
    program_data = {
        "application_process": "multi-stage process with peer review",
        "requirements": "comprehensive proposal"
    }
    
    level, score, indicators = assess_complexity(program_data)
    
    assert level in ["simple", "moderate", "complex", "very_complex"]
    assert 1 <= score <= 4
    assert "indicators" in indicators


def test_extract_deadlines():
    """Test deadline extraction."""
    program_data = {
        "deadline_info": "Annual deadline in March and rolling submissions"
    }
    
    deadlines = extract_deadlines(program_data)
    
    assert len(deadlines) > 0
    assert all("type" in d and "value" in d for d in deadlines)


def test_calculate_competition_score():
    """Test competition score calculation."""
    program_data = {
        "awards_made": 50,
        "applications_received": 200
    }
    
    score = calculate_competition_score(program_data)
    
    assert 0 <= score <= 1


def test_funding_fit_no_overlap():
    """Test funding fit with no overlap."""
    applicant_profile = {
        "funding_range": [100000, 200000]
    }
    
    program_data = {
        "min_funding": 500000,
        "max_funding": 1000000,
        "eligibility": "",
        "description": "",
        "objectives": "",
        "location_focus": "National",
        "is_active": True
    }
    
    total_score, component_scores = calculate_relevance_score(
        applicant_profile, program_data
    )
    
    # Funding fit should be low
    assert component_scores["funding_fit"] < 0.5

