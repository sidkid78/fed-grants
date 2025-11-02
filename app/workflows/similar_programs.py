"""
Workflow 4: Similar Programs

Find and cross-reference similar grant opportunities.
"""

from typing import Dict, Any, List
from datetime import datetime

from app.core.module import GrantDiscoveryModule
from app.core.context_manager import get_context, update_context


def execute_similar_programs(
    session_id: str,
    base_program_number: str,
    module: GrantDiscoveryModule
) -> Dict[str, Any]:
    """
    Execute the Similar Programs workflow.
    
    Identifies programs similar to a base program and cross-references
    with original discovery results.
    
    Args:
        session_id: Existing session identifier
        base_program_number: Reference program for similarity search
        module: GrantDiscoveryModule instance
        
    Returns:
        Dictionary containing similar programs with strategic classification
    """
    # Retrieve context
    context = get_context(session_id)
    
    if context is None:
        return {
            "status": "error",
            "message": f"Session ID '{session_id}' not found"
        }
    
    try:
        # Get base program information
        base_program = module.get_program_by_number(base_program_number)
        
        if base_program is None:
            return {
                "status": "error",
                "message": f"Base program '{base_program_number}' not found"
            }
        
        # Find similar programs
        similar_programs = module.find_similar_programs(base_program_number, limit=10)
        
        # Enhance with context-aware classification
        enhanced_results = _enhance_with_discovery_context(
            similar_programs,
            context
        )
        
        # Log workflow execution
        context.add_workflow_entry(
            workflow_type="SimilarPrograms",
            status="success",
            metadata={
                "base_program": base_program_number,
                "similar_programs_found": len(similar_programs)
            }
        )
        
        # Update context
        update_context(context)
        
        return {
            "status": "success",
            "session_id": session_id,
            "base_program": {
                "program_number": base_program_number,
                "program_title": base_program.get("program_title"),
                "department": base_program.get("department")
            },
            "similar_programs": enhanced_results,
            "summary": _create_similarity_summary(enhanced_results),
            "next_steps": _generate_similar_programs_next_steps(
                enhanced_results, session_id
            ),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        context.add_workflow_entry(
            workflow_type="SimilarPrograms",
            status="error",
            metadata={
                "base_program": base_program_number,
                "error": str(e)
            }
        )
        update_context(context)
        
        return {
            "status": "error",
            "session_id": session_id,
            "message": f"Similar programs search failed: {str(e)}"
        }


def _enhance_with_discovery_context(
    similar_programs: List[Dict[str, Any]],
    context
) -> List[Dict[str, Any]]:
    """
    Enhance similar programs with discovery context information.
    
    Classifies programs as 'high_synergy' (part of original discovery)
    or 'expansion_opportunity' (new discovery).
    """
    enhanced = []
    
    for program in similar_programs:
        program_number = program["program_number"]
        
        # Check if program was in original discovery results
        rank = context.get_program_rank(program_number)
        
        if rank is not None:
            # Found in original discovery - high synergy
            original_result = next(
                (p for p in context.discovery_results 
                 if p["program_number"] == program_number),
                None
            )
            
            enhanced_program = {
                **program,
                "classification": "high_synergy",
                "in_original_discovery": True,
                "original_rank": rank,
                "original_relevance_score": original_result.get("relevance_score") if original_result else None,
                "strategic_value": "Already identified as relevant - reinforce priority"
            }
        else:
            # New discovery - expansion opportunity
            enhanced_program = {
                **program,
                "classification": "expansion_opportunity",
                "in_original_discovery": False,
                "strategic_value": "New opportunity beyond original search"
            }
        
        enhanced.append(enhanced_program)
    
    return enhanced


def _create_similarity_summary(enhanced_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create summary of similarity analysis."""
    high_synergy = [p for p in enhanced_results if p["classification"] == "high_synergy"]
    expansion = [p for p in enhanced_results if p["classification"] == "expansion_opportunity"]
    
    return {
        "total_similar_programs": len(enhanced_results),
        "high_synergy_programs": len(high_synergy),
        "expansion_opportunities": len(expansion),
        "recommendation": _get_similarity_recommendation(high_synergy, expansion)
    }


def _get_similarity_recommendation(
    high_synergy: List[Dict[str, Any]],
    expansion: List[Dict[str, Any]]
) -> str:
    """Get recommendation based on similarity results."""
    if len(high_synergy) >= 3:
        return (
            "Multiple high-synergy programs identified. Consider developing "
            "a coordinated application strategy for these related opportunities."
        )
    elif len(expansion) >= 3:
        return (
            "Several expansion opportunities discovered. Review these programs "
            "for potential portfolio diversification."
        )
    else:
        return (
            "Balanced mix of synergistic and expansion opportunities. "
            "Prioritize based on organizational capacity and strategic goals."
        )


def _generate_similar_programs_next_steps(
    enhanced_results: List[Dict[str, Any]],
    session_id: str
) -> List[Dict[str, Any]]:
    """Generate next steps after similar programs analysis."""
    next_steps = []
    
    high_synergy = [p for p in enhanced_results if p["classification"] == "high_synergy"]
    expansion = [p for p in enhanced_results if p["classification"] == "expansion_opportunity"]
    
    # Recommend deep dive on top similar program
    if enhanced_results:
        top_similar = enhanced_results[0]
        next_steps.append({
            "action": "Deep-Dive Analysis",
            "description": f"Analyze '{top_similar['program_title']}' in detail",
            "program_number": top_similar['program_number'],
            "workflow": "DeepDive",
            "session_id": session_id
        })
    
    # If multiple high synergy programs, recommend strategy
    if len(high_synergy) >= 2:
        next_steps.append({
            "action": "Multi-Program Strategy",
            "description": f"Develop strategy for {len(high_synergy)} related programs",
            "program_numbers": [p['program_number'] for p in high_synergy[:3]],
            "workflow": "Strategy",
            "session_id": session_id
        })
    
    # If expansion opportunities, suggest selective deep-dive
    if expansion:
        next_steps.append({
            "action": "Evaluate Expansion Opportunities",
            "description": f"Review {len(expansion)} new opportunities for strategic fit"
        })
    
    return next_steps

