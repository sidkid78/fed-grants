"""
Workflow 1: Grant Discovery

Initial grant discovery based on applicant profile.
"""

from typing import Dict, Any
from datetime import datetime

from app.core.module import GrantDiscoveryModule
from app.core.context_manager import create_context
from app.models.context import Profile


def execute_grant_discovery(
    applicant_profile: Profile,
    module: GrantDiscoveryModule
) -> Dict[str, Any]:
    """
    Execute the Grant Discovery workflow.
    
    This is the entry point for discovering relevant grant programs.
    Creates a new session context and performs initial discovery analysis.
    
    Args:
        applicant_profile: Applicant's organizational profile
        module: GrantDiscoveryModule instance
        
    Returns:
        Dictionary containing discovery results and session information
    """
    # Create new context
    context = create_context(applicant_profile)
    
    try:
        # Perform discovery
        discovery_results = module.discover_grants(context, top_n=10)
        
        # Log workflow execution
        context.add_workflow_entry(
            workflow_type="Discovery",
            status="success",
            metadata={
                "programs_found": len(discovery_results),
                "top_score": discovery_results[0]["relevance_score"] if discovery_results else 0
            }
        )
        
        # Generate next steps
        next_steps = _generate_discovery_next_steps(discovery_results, context.session_id)
        
        return {
            "status": "success",
            "session_id": context.session_id,
            "applicant_profile": applicant_profile,
            "discovery_results": discovery_results,
            "summary": {
                "total_programs_found": len(discovery_results),
                "top_match": discovery_results[0] if discovery_results else None,
                "search_criteria": _summarize_search_criteria(applicant_profile)
            },
            "next_steps": next_steps,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        context.add_workflow_entry(
            workflow_type="Discovery",
            status="error",
            metadata={"error": str(e)}
        )
        
        return {
            "status": "error",
            "session_id": context.session_id,
            "message": f"Discovery workflow failed: {str(e)}"
        }


def _generate_discovery_next_steps(
    discovery_results: list,
    session_id: str
) -> list:
    """Generate context-aware next step recommendations."""
    next_steps = []
    
    if not discovery_results:
        next_steps.append({
            "action": "Refine Search",
            "description": "No programs found. Consider broadening search criteria."
        })
        return next_steps
    
    # Always recommend deep dive on top match
    top_program = discovery_results[0]
    next_steps.append({
        "action": "Deep-Dive Analysis",
        "description": f"Analyze '{top_program['program_title']}' in detail",
        "program_number": top_program['program_number'],
        "workflow": "DeepDive",
        "session_id": session_id
    })
    
    # If multiple strong matches, recommend strategy
    strong_matches = [p for p in discovery_results if p['relevance_score'] >= 0.7]
    if len(strong_matches) >= 2:
        next_steps.append({
            "action": "Multi-Program Strategy",
            "description": f"Develop strategy for {len(strong_matches)} high-scoring programs",
            "program_numbers": [p['program_number'] for p in strong_matches[:3]],
            "workflow": "Strategy",
            "session_id": session_id
        })
    
    # Recommend similar program exploration
    next_steps.append({
        "action": "Explore Similar Programs",
        "description": f"Find programs similar to '{top_program['program_title']}'",
        "base_program_number": top_program['program_number'],
        "workflow": "SimilarPrograms",
        "session_id": session_id
    })
    
    return next_steps


def _summarize_search_criteria(applicant_profile: Profile) -> Dict[str, Any]:
    """Summarize the search criteria used."""
    return {
        "organization_type": applicant_profile.get("organization_type"),
        "sector": applicant_profile.get("sector"),
        "location": applicant_profile.get("location"),
        "funding_range": applicant_profile.get("funding_range")
    }

