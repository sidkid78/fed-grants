"""
Workflow 5: Export Program Profiles

Consolidate and export comprehensive program intelligence.
"""

from typing import Dict, Any, List
from datetime import datetime

from app.core.module import GrantDiscoveryModule
from app.core.context_manager import get_context, update_context


def execute_export(
    session_id: str,
    program_numbers: List[str],
    module: GrantDiscoveryModule
) -> Dict[str, Any]:
    """
    Execute the Export Program Profiles workflow.
    
    Consolidates all generated intelligence into a comprehensive export package.
    
    Args:
        session_id: Existing session identifier
        program_numbers: List of programs to include in export
        module: GrantDiscoveryModule instance
        
    Returns:
        Dictionary containing comprehensive export package
    """
    # Retrieve context
    context = get_context(session_id)
    
    if context is None:
        return {
            "status": "error",
            "message": f"Session ID '{session_id}' not found"
        }
    
    try:
        # Generate export package
        export_package = {
            "journey_summary": _create_journey_summary(context),
            "program_profiles": _compile_program_profiles(program_numbers, context, module),
            "portfolio_analysis": _create_portfolio_analysis(program_numbers, context),
            "coordinated_timeline": _create_coordinated_timeline(program_numbers, context),
            "resource_requirements": _summarize_resource_requirements(program_numbers, context),
            "application_checklists": _generate_application_checklists(program_numbers, context),
            "success_strategies": _compile_success_strategies(program_numbers, context),
            "metadata": {
                "session_id": session_id,
                "export_date": datetime.utcnow().isoformat(),
                "program_count": len(program_numbers)
            }
        }
        
        # Log workflow execution
        context.add_workflow_entry(
            workflow_type="Export",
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
            "export_package": export_package,
            "completion_message": _create_completion_message(context),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        context.add_workflow_entry(
            workflow_type="Export",
            status="error",
            metadata={"error": str(e)}
        )
        update_context(context)
        
        return {
            "status": "error",
            "session_id": session_id,
            "message": f"Export generation failed: {str(e)}"
        }


def _create_journey_summary(context) -> Dict[str, Any]:
    """Create summary of the complete grant discovery journey."""
    workflow_summary = context.get_workflow_summary()
    
    return {
        "session_overview": {
            "session_id": context.session_id,
            "total_workflows_executed": workflow_summary["total_workflows_executed"],
            "workflow_breakdown": workflow_summary["workflow_breakdown"],
            "duration": context.last_updated
        },
        "applicant_profile": context.applicant_profile,
        "discovery_metrics": {
            "programs_discovered": len(context.discovery_results),
            "programs_analyzed": len(context.analyzed_programs),
            "top_match_score": context.discovery_results[0]["relevance_score"] if context.discovery_results else None
        },
        "journey_completion": {
            "discovery_completed": len(context.discovery_results) > 0,
            "deep_dives_completed": len(context.analyzed_programs) > 0,
            "strategy_developed": any(
                w["workflow_type"] == "Strategy" 
                for w in context.workflow_history
            ),
            "similar_programs_explored": any(
                w["workflow_type"] == "SimilarPrograms" 
                for w in context.workflow_history
            )
        }
    }


def _compile_program_profiles(
    program_numbers: List[str],
    context,
    module: GrantDiscoveryModule
) -> List[Dict[str, Any]]:
    """Compile comprehensive profiles for each program."""
    profiles = []
    
    for program_number in program_numbers:
        # Get cached analysis or perform new one
        analysis = context.get_cached_analysis(program_number)
        
        if analysis is None:
            analysis = module.analyze_program(program_number, context)
            context.cache_program_analysis(program_number, analysis)
        
        # Get original discovery information if available
        original_discovery = next(
            (p for p in context.discovery_results 
             if p.get("program_number") == program_number),
            None
        )
        
        profile = {
            "program_number": program_number,
            "program_title": analysis.get("program_title"),
            "department": analysis.get("department"),
            "comprehensive_analysis": analysis,
            "original_discovery_data": original_discovery,
            "application_readiness": _assess_application_readiness(analysis)
        }
        
        profiles.append(profile)
    
    return profiles


def _create_portfolio_analysis(
    program_numbers: List[str],
    context
) -> Dict[str, Any]:
    """Create portfolio-level analysis."""
    analyses = [
        context.get_cached_analysis(pn) 
        for pn in program_numbers 
        if context.get_cached_analysis(pn)
    ]
    
    complexity_distribution = {}
    for analysis in analyses:
        level = analysis.get("complexity", {}).get("level", "unknown")
        complexity_distribution[level] = complexity_distribution.get(level, 0) + 1
    
    total_funding_range = {
        "min_total": sum(
            a.get("funding", {}).get("min_amount", 0) 
            for a in analyses
        ),
        "max_total": sum(
            a.get("funding", {}).get("max_amount", 0) 
            for a in analyses
        )
    }
    
    return {
        "program_count": len(program_numbers),
        "complexity_distribution": complexity_distribution,
        "total_funding_potential": total_funding_range,
        "portfolio_diversification": _assess_diversification(analyses),
        "risk_profile": _assess_portfolio_risk_profile(analyses)
    }


def _create_coordinated_timeline(
    program_numbers: List[str],
    context
) -> Dict[str, Any]:
    """Create coordinated application timeline."""
    analyses = [
        context.get_cached_analysis(pn) 
        for pn in program_numbers 
        if context.get_cached_analysis(pn)
    ]
    
    # Sort by complexity (simple first)
    sorted_analyses = sorted(
        analyses,
        key=lambda x: x.get("complexity", {}).get("score", 0)
    )
    
    current_date = datetime.utcnow()
    timeline_items = []
    
    cumulative_days = 0
    for analysis in sorted_analyses:
        estimated_hours = analysis.get("complexity", {}).get("estimated_hours", 40)
        duration_days = (estimated_hours // 8) + 5
        
        start_date = current_date.replace(day=1) + timedelta(days=cumulative_days)
        end_date = start_date + timedelta(days=duration_days)
        
        timeline_items.append({
            "program_number": analysis["program_number"],
            "program_title": analysis["program_title"],
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
            "duration_days": duration_days,
            "milestones": _create_program_milestones(analysis)
        })
        
        cumulative_days += duration_days + 7  # Add buffer between applications
    
    return {
        "total_duration_weeks": cumulative_days // 7,
        "timeline": timeline_items,
        "critical_deadlines": _identify_critical_deadlines(timeline_items)
    }


def _summarize_resource_requirements(
    program_numbers: List[str],
    context
) -> Dict[str, Any]:
    """Summarize resource requirements across all programs."""
    analyses = [
        context.get_cached_analysis(pn) 
        for pn in program_numbers 
        if context.get_cached_analysis(pn)
    ]
    
    total_hours = sum(
        a.get("complexity", {}).get("estimated_hours", 40) 
        for a in analyses
    )
    
    return {
        "total_estimated_hours": total_hours,
        "staffing_requirements": {
            "grant_writer": f"{total_hours // 160:.1f} FTE months",
            "program_director": "0.25 FTE",
            "finance_staff": "0.15 FTE"
        },
        "budget_estimate": {
            "staff_time": f"${total_hours * 50:,.2f}",
            "consulting": "$5,000 - $15,000",
            "total_range": f"${(total_hours * 50) + 5000:,.2f} - ${(total_hours * 50) + 15000:,.2f}"
        },
        "document_requirements": _compile_document_requirements(analyses)
    }


def _generate_application_checklists(
    program_numbers: List[str],
    context
) -> List[Dict[str, Any]]:
    """Generate application checklists for each program."""
    checklists = []
    
    for program_number in program_numbers:
        analysis = context.get_cached_analysis(program_number)
        if analysis:
            checklist = {
                "program_number": program_number,
                "program_title": analysis.get("program_title"),
                "checklist_items": [
                    "Review and confirm eligibility requirements",
                    "Gather required organizational documents",
                    "Prepare program narrative",
                    "Develop detailed budget and justification",
                    "Collect required attachments",
                    "Complete application forms",
                    "Internal review and approval",
                    "Submit application"
                ],
                "critical_items": _identify_critical_items(analysis)
            }
            checklists.append(checklist)
    
    return checklists


def _compile_success_strategies(
    program_numbers: List[str],
    context
) -> Dict[str, Any]:
    """Compile success strategies across all programs."""
    return {
        "universal_strategies": [
            "Start applications early to allow for thorough review",
            "Engage program officers for technical assistance",
            "Use clear, concise language aligned with program objectives",
            "Provide concrete data and measurable outcomes",
            "Address evaluation criteria explicitly",
            "Follow formatting requirements precisely"
        ],
        "program_specific_strategies": _generate_program_specific_strategies(
            program_numbers, context
        ),
        "competitive_advantages": [
            "Leverage organizational strengths",
            "Demonstrate unique qualifications",
            "Show strong community partnerships",
            "Present clear sustainability plan"
        ]
    }


def _assess_application_readiness(analysis: Dict[str, Any]) -> str:
    """Assess organization's readiness to apply."""
    complexity_score = analysis.get("complexity", {}).get("score", 0)
    
    if complexity_score <= 2:
        return "Ready - Can proceed with application"
    elif complexity_score == 3:
        return "Prepare - Requires dedicated resources"
    else:
        return "Plan - Needs significant preparation and expert support"


def _assess_diversification(analyses: List[Dict[str, Any]]) -> str:
    """Assess portfolio diversification."""
    departments = set(a.get("department") for a in analyses)
    
    if len(departments) >= 3:
        return "Highly diversified - Multiple federal departments"
    elif len(departments) == 2:
        return "Moderately diversified - Two departments"
    else:
        return "Focused - Single department concentration"


def _assess_portfolio_risk_profile(analyses: List[Dict[str, Any]]) -> str:
    """Assess overall portfolio risk."""
    avg_competition = sum(
        a.get("competition", {}).get("award_rate", 50) 
        for a in analyses
    ) / len(analyses) if analyses else 50
    
    if avg_competition >= 40:
        return "Low risk - Generally favorable success rates"
    elif avg_competition >= 20:
        return "Moderate risk - Mixed competition levels"
    else:
        return "High risk - Highly competitive portfolio"


def _create_program_milestones(analysis: Dict[str, Any]) -> List[str]:
    """Create milestone list for a program."""
    return [
        "Application start",
        "First draft complete",
        "Internal review",
        "Final revisions",
        "Submission"
    ]


def _identify_critical_deadlines(timeline_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Identify critical deadlines from timeline."""
    return [
        {
            "program": item["program_title"],
            "deadline": item["end_date"],
            "priority": "high"
        }
        for item in timeline_items[:3]  # Top 3 programs
    ]


def _compile_document_requirements(analyses: List[Dict[str, Any]]) -> List[str]:
    """Compile common document requirements."""
    return [
        "IRS 501(c)(3) determination letter",
        "Audited financial statements",
        "Board of Directors list",
        "Organizational chart",
        "Current operating budget",
        "Program budgets and narratives",
        "Letters of support",
        "MOU/MOA for partnerships"
    ]


def _generate_program_specific_strategies(
    program_numbers: List[str],
    context
) -> List[Dict[str, Any]]:
    """Generate program-specific strategies."""
    strategies = []
    
    for program_number in program_numbers:
        analysis = context.get_cached_analysis(program_number)
        if analysis:
            complexity_level = analysis.get("complexity", {}).get("level", "unknown")
            
            strategy = {
                "program_number": program_number,
                "program_title": analysis.get("program_title"),
                "key_strategy": _get_complexity_based_strategy(complexity_level)
            }
            strategies.append(strategy)
    
    return strategies


def _get_complexity_based_strategy(complexity_level: str) -> str:
    """Get strategy based on complexity level."""
    strategies = {
        "simple": "Focus on clear, concise responses and complete documentation",
        "moderate": "Invest time in strong narrative development and detailed budget",
        "complex": "Engage experienced grant writers and allow ample review time",
        "very_complex": "Consider consultant support and build extra time for multi-stage process"
    }
    return strategies.get(complexity_level, "Standard application approach")


def _create_completion_message(context) -> str:
    """Create completion message for the export."""
    workflow_count = len(context.workflow_history)
    programs_analyzed = len(context.analyzed_programs)
    
    return (
        f"Grant Discovery Journey Complete! "
        f"Executed {workflow_count} workflows, analyzed {programs_analyzed} programs, "
        f"and generated comprehensive export package. Ready for application development."
    )


# Required for timeline calculation
from datetime import timedelta

