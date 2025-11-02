"""
Workflow 2: Program Deep-Dive

Comprehensive analysis of a single grant program with caching.
"""

from typing import Dict, Any, Optional
from datetime import datetime

from app.core.module import GrantDiscoveryModule
from app.core.context_manager import get_context, update_context
from app.models.context import GrantDiscoveryContext


def execute_deep_dive(
    session_id: str,
    program_number: str,
    module: GrantDiscoveryModule
) -> Dict[str, Any]:
    """
    Execute the Program Deep-Dive workflow.
    
    Performs comprehensive analysis of a single program with context-aware caching.
    
    Args:
        session_id: Existing session identifier
        program_number: Program to analyze
        module: GrantDiscoveryModule instance
        
    Returns:
        Dictionary containing comprehensive program analysis
    """
    # Retrieve context
    context = get_context(session_id)
    
    if context is None:
        return {
            "status": "error",
            "message": f"Session ID '{session_id}' not found"
        }
    
    try:
        # Check cache first
        cached_analysis = context.get_cached_analysis(program_number)
        
        if cached_analysis:
            # Return cached result
            context.add_workflow_entry(
                workflow_type="DeepDive",
                status="success_cached",
                metadata={"program_number": program_number}
            )
            
            return {
                "status": "success",
                "session_id": session_id,
                "program_number": program_number,
                "analysis": cached_analysis,
                "cached": True,
                "next_steps": _generate_deep_dive_next_steps(cached_analysis, context),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        # Perform new analysis
        analysis = module.analyze_program(program_number, context)
        
        if analysis.get("status") == "error":
            return analysis
        
        # Cache the analysis
        context.cache_program_analysis(program_number, analysis)
        
        # Log workflow execution
        context.add_workflow_entry(
            workflow_type="DeepDive",
            status="success",
            metadata={
                "program_number": program_number,
                "complexity_level": analysis.get("complexity", {}).get("level")
            }
        )
        
        # Update context
        update_context(context)
        
        # Generate next steps
        next_steps = _generate_deep_dive_next_steps(analysis, context)
        
        return {
            "status": "success",
            "session_id": session_id,
            "program_number": program_number,
            "analysis": analysis,
            "cached": False,
            "next_steps": next_steps,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        context.add_workflow_entry(
            workflow_type="DeepDive",
            status="error",
            metadata={
                "program_number": program_number,
                "error": str(e)
            }
        )
        update_context(context)
        
        return {
            "status": "error",
            "session_id": session_id,
            "message": f"Deep-dive analysis failed: {str(e)}"
        }


def _generate_deep_dive_next_steps(
    analysis: Dict[str, Any],
    context: GrantDiscoveryContext
) -> list:
    """Generate context-aware next steps after deep-dive."""
    next_steps = []
    
    program_number = analysis.get("program_number")
    
    # Recommend similar programs
    next_steps.append({
        "action": "Explore Similar Programs",
        "description": f"Find programs similar to this one",
        "base_program_number": program_number,
        "workflow": "SimilarPrograms",
        "session_id": context.session_id
    })
    
    # If there are other top discoveries, recommend strategy
    top_programs = context.get_top_discoveries(limit=3)
    other_programs = [p for p in top_programs if p['program_number'] != program_number]
    
    if other_programs:
        next_steps.append({
            "action": "Develop Application Strategy",
            "description": f"Create coordinated strategy for {len(other_programs) + 1} programs",
            "program_numbers": [program_number] + [p['program_number'] for p in other_programs],
            "workflow": "Strategy",
            "session_id": context.session_id
        })
    
    # Recommend export if multiple programs analyzed
    if len(context.analyzed_programs) >= 2:
        next_steps.append({
            "action": "Export Program Profiles",
            "description": f"Generate comprehensive export for {len(context.analyzed_programs)} analyzed programs",
            "program_numbers": list(context.analyzed_programs.keys()),
            "workflow": "Export",
            "session_id": context.session_id
        })
    
    return next_steps

