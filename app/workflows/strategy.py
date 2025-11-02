"""
Workflow 3: Application Strategy

Multi-program application strategy development.
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta

from app.core.module import GrantDiscoveryModule
from app.core.context_manager import get_context, update_context


def execute_application_strategy(
    session_id: str,
    program_numbers: List[str],
    module: GrantDiscoveryModule
) -> Dict[str, Any]:
    """
    Execute the Application Strategy workflow.
    
    Develops a coordinated multi-program application strategy.
    
    Args:
        session_id: Existing session identifier
        program_numbers: List of programs to include in strategy
        module: GrantDiscoveryModule instance
        
    Returns:
        Dictionary containing integrated application strategy
    """
    # Retrieve context
    context = get_context(session_id)
    
    if context is None:
        return {
            "status": "error",
            "message": f"Session ID '{session_id}' not found"
        }
    
    try:
        # Ensure all programs are analyzed
        program_analyses = []
        for program_number in program_numbers:
            analysis = context.get_cached_analysis(program_number)
            
            if analysis is None:
                # Perform analysis if not cached
                analysis = module.analyze_program(program_number, context)
                context.cache_program_analysis(program_number, analysis)
            
            program_analyses.append(analysis)
        
        # Develop integrated strategy
        strategy = _develop_integrated_strategy(program_analyses, context)
        
        # Log workflow execution
        context.add_workflow_entry(
            workflow_type="Strategy",
            status="success",
            metadata={
                "program_count": len(program_numbers),
                "programs": program_numbers
            }
        )
        
        # Update context
        update_context(context)
        
        return {
            "status": "success",
            "session_id": session_id,
            "program_count": len(program_numbers),
            "strategy": strategy,
            "next_steps": _generate_strategy_next_steps(program_numbers, session_id),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        context.add_workflow_entry(
            workflow_type="Strategy",
            status="error",
            metadata={"error": str(e)}
        )
        update_context(context)
        
        return {
            "status": "error",
            "session_id": session_id,
            "message": f"Strategy development failed: {str(e)}"
        }


def _develop_integrated_strategy(
    program_analyses: List[Dict[str, Any]],
    context
) -> Dict[str, Any]:
    """Develop comprehensive multi-program strategy."""
    
    # Sort programs by complexity and priority
    sorted_programs = sorted(
        program_analyses,
        key=lambda x: (
            -x.get("strategic_fit", {}).get("relevance_score", 0),
            x.get("complexity", {}).get("score", 0)
        )
    )
    
    # Generate optimized timeline
    timeline = _generate_optimized_timeline(sorted_programs)
    
    # Identify reusable components
    reusable_components = _identify_reusable_components(sorted_programs)
    
    # Risk assessment
    risk_analysis = _assess_portfolio_risk(sorted_programs)
    
    # Resource allocation
    resource_plan = _create_resource_plan(sorted_programs)
    
    # Success maximization tactics
    success_tactics = _generate_success_tactics(sorted_programs)
    
    return {
        "executive_summary": _create_executive_summary(sorted_programs, timeline),
        "recommended_sequence": [
            {
                "program_number": p["program_number"],
                "program_title": p["program_title"],
                "priority": idx + 1,
                "rationale": _get_sequencing_rationale(p, idx)
            }
            for idx, p in enumerate(sorted_programs)
        ],
        "optimized_timeline": timeline,
        "reusable_components": reusable_components,
        "resource_allocation": resource_plan,
        "risk_analysis": risk_analysis,
        "success_tactics": success_tactics,
        "parallel_opportunities": _identify_parallel_opportunities(sorted_programs)
    }


def _generate_optimized_timeline(programs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate an optimized application timeline."""
    timeline = []
    current_date = datetime.utcnow()
    
    for idx, program in enumerate(programs):
        complexity = program.get("complexity", {})
        estimated_hours = complexity.get("estimated_hours", 40)
        
        # Calculate start and end dates
        start_date = current_date + timedelta(days=idx * 7)  # Stagger starts
        duration_days = (estimated_hours // 8) + 5  # Convert hours to days, add buffer
        end_date = start_date + timedelta(days=duration_days)
        
        timeline.append({
            "program_number": program["program_number"],
            "program_title": program["program_title"],
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
            "duration_days": duration_days,
            "estimated_hours": estimated_hours,
            "complexity_level": complexity.get("level", "unknown")
        })
    
    return {
        "total_duration_weeks": len(programs) * 2,  # Rough estimate
        "program_timelines": timeline,
        "critical_path": timeline[0]["program_number"] if timeline else None
    }


def _identify_reusable_components(programs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Identify application components that can be reused."""
    return [
        {
            "component": "Organization Background",
            "applicable_to": "all_programs",
            "description": "Standard organizational history and mission statement"
        },
        {
            "component": "Financial Statements",
            "applicable_to": "all_programs",
            "description": "Audited financial statements and 990 forms"
        },
        {
            "component": "Board Information",
            "applicable_to": "all_programs",
            "description": "Board roster and governance documents"
        },
        {
            "component": "Program Narratives",
            "applicable_to": "program_specific",
            "description": "Tailored program descriptions (may share core elements)"
        }
    ]


def _assess_portfolio_risk(programs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Assess risk across the portfolio."""
    total_programs = len(programs)
    high_competition = sum(1 for p in programs 
                          if p.get("competition", {}).get("award_rate", 100) < 25)
    
    return {
        "overall_risk": "moderate" if high_competition / total_programs < 0.5 else "high",
        "high_competition_programs": high_competition,
        "risk_mitigation_strategies": [
            "Diversify across multiple funding sources",
            "Prioritize programs with higher success rates",
            "Invest in professional grant writing support for competitive programs",
            "Build relationships with program officers before applying"
        ]
    }


def _create_resource_plan(programs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create resource allocation plan."""
    total_hours = sum(p.get("complexity", {}).get("estimated_hours", 40) 
                     for p in programs)
    
    return {
        "total_estimated_hours": total_hours,
        "recommended_staffing": {
            "grant_writer": f"{total_hours // 40} FTE equivalent",
            "program_staff": "0.25 FTE for all programs",
            "financial_staff": "0.1 FTE for all programs"
        },
        "budget_estimate": {
            "internal_staff_time": f"${total_hours * 50:.2f}",  # $50/hour estimate
            "external_consultants": "$5,000 - $15,000 (if needed)",
            "total_estimate": f"${(total_hours * 50) + 10000:.2f}"
        }
    }


def _generate_success_tactics(programs: List[Dict[str, Any]]) -> List[str]:
    """Generate success maximization tactics."""
    return [
        "Submit applications at least 1 week before deadline",
        "Request technical assistance from program officers",
        "Engage external reviewers to critique proposals before submission",
        "Ensure all eligibility requirements are clearly addressed",
        "Use concrete data and metrics to demonstrate need and capacity",
        "Follow application formatting requirements precisely",
        "Build partnerships to strengthen applications where applicable"
    ]


def _identify_parallel_opportunities(programs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Identify programs that can be pursued in parallel."""
    parallel = []
    
    simple_programs = [p for p in programs 
                      if p.get("complexity", {}).get("level") == "simple"]
    
    if len(simple_programs) >= 2:
        parallel.append({
            "group": "Simple Applications",
            "programs": [p["program_number"] for p in simple_programs],
            "rationale": "Low complexity allows parallel processing"
        })
    
    return parallel


def _create_executive_summary(
    programs: List[Dict[str, Any]],
    timeline: Dict[str, Any]
) -> str:
    """Create executive summary of the strategy."""
    total_programs = len(programs)
    total_duration = timeline.get("total_duration_weeks", 0)
    
    return (
        f"Coordinated application strategy for {total_programs} federal grant programs. "
        f"Recommended timeline: {total_duration} weeks. "
        f"Strategy prioritizes programs with highest strategic fit while managing complexity "
        f"and resource constraints. Includes identification of reusable components to "
        f"maximize efficiency and success probability."
    )


def _get_sequencing_rationale(program: Dict[str, Any], index: int) -> str:
    """Get rationale for program sequencing."""
    if index == 0:
        return "Top priority based on strategic fit and feasibility"
    elif index == 1:
        return "High priority with manageable complexity"
    else:
        return "Strategic opportunity to pursue after higher priorities"


def _generate_strategy_next_steps(program_numbers: List[str], session_id: str) -> List[Dict[str, Any]]:
    """Generate next steps after strategy development."""
    return [
        {
            "action": "Export Program Profiles",
            "description": f"Generate comprehensive export package for {len(program_numbers)} programs",
            "program_numbers": program_numbers,
            "workflow": "Export",
            "session_id": session_id
        },
        {
            "action": "Begin Application Development",
            "description": "Start with highest priority program from recommended sequence"
        }
    ]

