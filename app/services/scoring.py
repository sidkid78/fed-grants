"""
Scoring and Analysis Services

This module provides utility functions for relevance scoring, semantic matching,
data extraction, and complexity assessment.
"""

import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime


# Sector to keyword mappings for semantic matching
SECTOR_MAPPINGS = {
    "healthcare": ["health", "medical", "wellness", "hospital", "clinic", "patient", "care"],
    "education": ["education", "school", "student", "learning", "training", "academic", "university"],
    "environment": ["conservation", "climate", "energy", "pollution", "sustainability", "green"],
    "agriculture": ["farm", "agriculture", "rural", "crop", "livestock", "food"],
    "technology": ["innovation", "digital", "tech", "software", "data", "IT", "cyber"],
    "housing": ["housing", "shelter", "affordable", "homelessness", "residential"],
    "economic_development": ["business", "economic", "development", "jobs", "employment", "workforce"]
}

# Relevance scoring weights
RELEVANCE_WEIGHTS = {
    "eligibility_match": 0.40,
    "funding_fit": 0.25,
    "objective_alignment": 0.20,
    "geographic_relevance": 0.10,
    "program_activity": 0.05
}

# Deadline extraction patterns
DEADLINE_PATTERNS = {
    "fixed_date": r"\b(\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2})\b",
    "monthly": r"\b(monthly|each month|every month)\b",
    "quarterly": r"\b(quarterly|each quarter|every quarter)\b",
    "rolling": r"\b(rolling|continuous|ongoing)\b",
    "annual": r"\b(annual|annually|yearly|each year)\b"
}

# Eligibility extraction patterns
ELIGIBILITY_PATTERNS = {
    "nonprofit": r"\b(nonprofit|non-profit|501\(c\)\(3\)|NGO)\b",
    "for_profit": r"\b(for-profit|private sector|business|company)\b",
    "government": r"\b(government|municipal|state|local|federal)\b",
    "educational": r"\b(educational|school|university|college)\b",
    "tribal": r"\b(tribal|indigenous|native)\b"
}


def calculate_relevance_score(
    applicant_profile: Dict[str, Any],
    program_data: Dict[str, Any]
) -> Tuple[float, Dict[str, float]]:
    """
    Calculate a weighted relevance score for a program against an applicant profile.
    
    Args:
        applicant_profile: Applicant's organizational profile
        program_data: Federal assistance program data
        
    Returns:
        Tuple of (total_score, component_scores)
    """
    component_scores = {}
    
    # Eligibility Match (40%)
    component_scores["eligibility_match"] = _score_eligibility_match(
        applicant_profile, program_data
    )
    
    # Funding Fit (25%)
    component_scores["funding_fit"] = _score_funding_fit(
        applicant_profile, program_data
    )
    
    # Objective Alignment (20%)
    component_scores["objective_alignment"] = _score_objective_alignment(
        applicant_profile, program_data
    )
    
    # Geographic Relevance (10%)
    component_scores["geographic_relevance"] = _score_geographic_relevance(
        applicant_profile, program_data
    )
    
    # Program Activity (5%)
    component_scores["program_activity"] = _score_program_activity(program_data)
    
    # Calculate weighted total
    total_score = sum(
        component_scores[key] * RELEVANCE_WEIGHTS[key]
        for key in RELEVANCE_WEIGHTS.keys()
    )
    
    return total_score, component_scores


def _score_eligibility_match(
    applicant_profile: Dict[str, Any],
    program_data: Dict[str, Any]
) -> float:
    """Score eligibility match (0.0 to 1.0)."""
    org_type = applicant_profile.get("organization_type", "").lower()
    program_eligibility = program_data.get("eligibility", "").lower()
    
    # Check if organization type is mentioned in eligibility
    if org_type in program_eligibility:
        return 1.0
    
    # Check for general eligibility indicators
    if "all" in program_eligibility or "any" in program_eligibility:
        return 0.8
    
    # Partial match
    for pattern_name, pattern in ELIGIBILITY_PATTERNS.items():
        if re.search(pattern, program_eligibility, re.IGNORECASE):
            if org_type in pattern_name:
                return 1.0
    
    return 0.3  # Default low score if no clear match


def _score_funding_fit(
    applicant_profile: Dict[str, Any],
    program_data: Dict[str, Any]
) -> float:
    """Score funding fit (0.0 to 1.0)."""
    funding_range = applicant_profile.get("funding_range", [0, float('inf')])
    min_needed, max_needed = funding_range[0], funding_range[1]
    
    # Extract program funding amounts
    program_min = program_data.get("min_funding", 0)
    program_max = program_data.get("max_funding", float('inf'))
    
    # Check for overlap
    if program_max < min_needed or program_min > max_needed:
        return 0.2  # No overlap
    
    # Calculate overlap percentage
    overlap_min = max(min_needed, program_min)
    overlap_max = min(max_needed, program_max)
    overlap_range = overlap_max - overlap_min
    needed_range = max_needed - min_needed
    
    if needed_range > 0:
        overlap_ratio = overlap_range / needed_range
        return min(1.0, overlap_ratio)
    
    return 0.7  # Default moderate score


def _score_objective_alignment(
    applicant_profile: Dict[str, Any],
    program_data: Dict[str, Any]
) -> float:
    """Score objective alignment using semantic matching (0.0 to 1.0)."""
    sector = applicant_profile.get("sector", "").lower()
    program_description = program_data.get("description", "").lower()
    program_objectives = program_data.get("objectives", "").lower()
    
    combined_program_text = f"{program_description} {program_objectives}"
    
    # Get keywords for the sector
    keywords = SECTOR_MAPPINGS.get(sector, [])
    
    if not keywords:
        return 0.5  # Neutral score if sector unknown
    
    # Count keyword matches
    matches = sum(1 for keyword in keywords if keyword in combined_program_text)
    
    # Calculate score based on match ratio
    match_ratio = matches / len(keywords) if keywords else 0
    return min(1.0, match_ratio * 1.5)  # Boost score slightly


def _score_geographic_relevance(
    applicant_profile: Dict[str, Any],
    program_data: Dict[str, Any]
) -> float:
    """Score geographic relevance (0.0 to 1.0)."""
    applicant_location = applicant_profile.get("location", "").lower()
    program_location = program_data.get("location_focus", "").lower()
    
    if not program_location or "national" in program_location or "all" in program_location:
        return 1.0  # National programs are always relevant
    
    if applicant_location in program_location:
        return 1.0  # Direct match
    
    # Check for state/region matches
    if any(loc in program_location for loc in applicant_location.split()):
        return 0.8
    
    return 0.4  # Default if no geographic match


def _score_program_activity(program_data: Dict[str, Any]) -> float:
    """Score program activity status (0.0 to 1.0)."""
    is_active = program_data.get("is_active", True)
    return 1.0 if is_active else 0.0


def assess_complexity(program_data: Dict[str, Any]) -> Tuple[str, int, Dict[str, Any]]:
    """
    Assess application complexity for a grant program.
    
    Args:
        program_data: Federal assistance program data
        
    Returns:
        Tuple of (complexity_level, score, indicators)
    """
    description = program_data.get("application_process", "").lower()
    requirements = program_data.get("requirements", "").lower()
    
    combined_text = f"{description} {requirements}"
    
    # Complexity indicators
    indicators = {
        "simple": ["simple", "basic", "straightforward", "minimal"],
        "moderate": ["detailed", "narrative", "budget", "proposal"],
        "complex": ["multiple forms", "technical", "extensive", "comprehensive"],
        "very_complex": ["multi-stage", "peer review", "site visit", "evaluation panel"]
    }
    
    # Count matches for each level
    scores = {}
    for level, keywords in indicators.items():
        scores[level] = sum(1 for keyword in keywords if keyword in combined_text)
    
    # Determine complexity level
    if scores["very_complex"] > 0:
        return "very_complex", 4, {"indicators": indicators["very_complex"]}
    elif scores["complex"] > 1:
        return "complex", 3, {"indicators": indicators["complex"]}
    elif scores["moderate"] > 1:
        return "moderate", 2, {"indicators": indicators["moderate"]}
    else:
        return "simple", 1, {"indicators": indicators["simple"]}


def extract_deadlines(program_data: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Extract deadline information from program text.
    
    Args:
        program_data: Federal assistance program data
        
    Returns:
        List of extracted deadline information
    """
    deadline_text = program_data.get("deadline_info", "")
    deadlines = []
    
    for deadline_type, pattern in DEADLINE_PATTERNS.items():
        matches = re.findall(pattern, deadline_text, re.IGNORECASE)
        if matches:
            for match in matches:
                deadlines.append({
                    "type": deadline_type,
                    "value": match if isinstance(match, str) else match[0]
                })
    
    return deadlines


def extract_eligibility_requirements(program_data: Dict[str, Any]) -> Dict[str, List[str]]:
    """
    Extract structured eligibility requirements from program text.
    
    Args:
        program_data: Federal assistance program data
        
    Returns:
        Dictionary of categorized eligibility requirements
    """
    eligibility_text = program_data.get("eligibility", "")
    requirements = {category: [] for category in ELIGIBILITY_PATTERNS.keys()}
    
    for category, pattern in ELIGIBILITY_PATTERNS.items():
        matches = re.findall(pattern, eligibility_text, re.IGNORECASE)
        if matches:
            requirements[category] = matches
    
    return requirements


def calculate_competition_score(program_data: Dict[str, Any]) -> float:
    """
    Calculate competition/award rate score for a program.
    
    Args:
        program_data: Federal assistance program data
        
    Returns:
        Competition score (0.0 to 1.0, higher = less competitive)
    """
    awards_made = program_data.get("awards_made", 0)
    applications_received = program_data.get("applications_received", 1)
    
    if applications_received == 0:
        return 0.5  # Unknown competition level
    
    award_rate = awards_made / applications_received
    return min(1.0, award_rate * 2)  # Scale to 0-1 range

