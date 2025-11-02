"""
MCP Server Interface and Workflow Router

This module provides the interface layer for client applications to interact
with the Grant Discovery System.
"""

from typing import Dict, Any, Optional, List

from app.core.module import GrantDiscoveryModule
from app.workflows.discovery import execute_grant_discovery
from app.workflows.deep_dive import execute_deep_dive
from app.workflows.strategy import execute_application_strategy
from app.workflows.similar_programs import execute_similar_programs
from app.workflows.export import execute_export


def handle_grant_discovery_workflow(
    workflow: str,
    gdm: GrantDiscoveryModule,
    **kwargs
) -> Dict[str, Any]:
    """
    Main workflow router that directs requests to appropriate workflow handlers.
    
    This function serves as the primary entry point for the MCP server interface.
    It routes workflow requests, manages parameters, and ensures proper session handling.
    
    Args:
        workflow: Type of workflow to execute
                 Options: 'Discovery', 'DeepDive', 'Strategy', 'SimilarPrograms', 'Export'
        gdm: GrantDiscoveryModule instance
        **kwargs: Workflow-specific parameters
        
    Returns:
        Dictionary containing workflow results and status
        
    Raises:
        ValueError: If required parameters are missing or invalid
    """
    # Workflow mapping
    workflow_map = {
        'Discovery': _handle_discovery,
        'DeepDive': _handle_deep_dive,
        'Strategy': _handle_strategy,
        'SimilarPrograms': _handle_similar_programs,
        'Export': _handle_export
    }
    
    # Validate workflow type
    if workflow not in workflow_map:
        return {
            "status": "error",
            "message": f"Unknown workflow type: '{workflow}'. "
                      f"Valid options: {', '.join(workflow_map.keys())}"
        }
    
    try:
        # Route to appropriate handler
        handler = workflow_map[workflow]
        result = handler(gdm, **kwargs)
        return result
        
    except KeyError as e:
        return {
            "status": "error",
            "message": f"Missing required parameter: {str(e)}"
        }
    except ValueError as e:
        return {
            "status": "error",
            "message": f"Invalid parameter value: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "critical_error",
            "message": f"An unexpected error occurred: {str(e)}"
        }


def _handle_discovery(
    gdm: GrantDiscoveryModule,
    **kwargs
) -> Dict[str, Any]:
    """Handle Discovery workflow requests."""
    if 'applicant_profile' not in kwargs:
        raise ValueError("Workflow 'Discovery' requires 'applicant_profile' parameter")
    
    applicant_profile = kwargs['applicant_profile']
    return execute_grant_discovery(applicant_profile, gdm)


def _handle_deep_dive(
    gdm: GrantDiscoveryModule,
    **kwargs
) -> Dict[str, Any]:
    """Handle DeepDive workflow requests."""
    if 'session_id' not in kwargs:
        raise ValueError("Workflow 'DeepDive' requires 'session_id' parameter")
    if 'program_number' not in kwargs:
        raise ValueError("Workflow 'DeepDive' requires 'program_number' parameter")
    
    session_id = kwargs['session_id']
    program_number = kwargs['program_number']
    
    return execute_deep_dive(session_id, program_number, gdm)


def _handle_strategy(
    gdm: GrantDiscoveryModule,
    **kwargs
) -> Dict[str, Any]:
    """Handle Strategy workflow requests."""
    if 'session_id' not in kwargs:
        raise ValueError("Workflow 'Strategy' requires 'session_id' parameter")
    if 'program_numbers' not in kwargs:
        raise ValueError("Workflow 'Strategy' requires 'program_numbers' parameter")
    
    session_id = kwargs['session_id']
    program_numbers = kwargs['program_numbers']
    
    if not isinstance(program_numbers, list):
        raise ValueError("'program_numbers' must be a list")
    
    return execute_application_strategy(session_id, program_numbers, gdm)


def _handle_similar_programs(
    gdm: GrantDiscoveryModule,
    **kwargs
) -> Dict[str, Any]:
    """Handle SimilarPrograms workflow requests."""
    if 'session_id' not in kwargs:
        raise ValueError("Workflow 'SimilarPrograms' requires 'session_id' parameter")
    if 'base_program_number' not in kwargs:
        raise ValueError("Workflow 'SimilarPrograms' requires 'base_program_number' parameter")
    
    session_id = kwargs['session_id']
    base_program_number = kwargs['base_program_number']
    
    return execute_similar_programs(session_id, base_program_number, gdm)


def _handle_export(
    gdm: GrantDiscoveryModule,
    **kwargs
) -> Dict[str, Any]:
    """Handle Export workflow requests."""
    if 'session_id' not in kwargs:
        raise ValueError("Workflow 'Export' requires 'session_id' parameter")
    if 'program_numbers' not in kwargs:
        raise ValueError("Workflow 'Export' requires 'program_numbers' parameter")
    
    session_id = kwargs['session_id']
    program_numbers = kwargs['program_numbers']
    
    if not isinstance(program_numbers, list):
        raise ValueError("'program_numbers' must be a list")
    
    return execute_export(session_id, program_numbers, gdm)


# Convenience functions for direct workflow access

def grant_discovery_prompt(
    applicant_profile: Dict[str, Any],
    gdm: GrantDiscoveryModule
) -> str:
    """
    Execute Grant Discovery workflow and return formatted Markdown output.
    
    Args:
        applicant_profile: Applicant's organizational profile
        gdm: GrantDiscoveryModule instance
        
    Returns:
        Formatted Markdown string with discovery results
    """
    result = execute_grant_discovery(applicant_profile, gdm)
    return _format_discovery_markdown(result)


def program_deep_dive_prompt(
    session_id: str,
    program_number: str,
    gdm: GrantDiscoveryModule
) -> str:
    """
    Execute Program Deep-Dive workflow and return formatted Markdown output.
    
    Args:
        session_id: Existing session identifier
        program_number: Program to analyze
        gdm: GrantDiscoveryModule instance
        
    Returns:
        Formatted Markdown string with analysis results
    """
    result = execute_deep_dive(session_id, program_number, gdm)
    return _format_deep_dive_markdown(result)


def application_strategy_prompt(
    session_id: str,
    program_numbers: List[str],
    gdm: GrantDiscoveryModule
) -> str:
    """
    Execute Application Strategy workflow and return formatted Markdown output.
    
    Args:
        session_id: Existing session identifier
        program_numbers: List of programs to include in strategy
        gdm: GrantDiscoveryModule instance
        
    Returns:
        Formatted Markdown string with strategy
    """
    result = execute_application_strategy(session_id, program_numbers, gdm)
    return _format_strategy_markdown(result)


def similar_programs_prompt(
    session_id: str,
    base_program_number: str,
    gdm: GrantDiscoveryModule
) -> str:
    """
    Execute Similar Programs workflow and return formatted Markdown output.
    
    Args:
        session_id: Existing session identifier
        base_program_number: Reference program for similarity search
        gdm: GrantDiscoveryModule instance
        
    Returns:
        Formatted Markdown string with similar programs
    """
    result = execute_similar_programs(session_id, base_program_number, gdm)
    return _format_similar_programs_markdown(result)


def export_program_profiles_prompt(
    session_id: str,
    program_numbers: List[str],
    gdm: GrantDiscoveryModule
) -> str:
    """
    Execute Export Program Profiles workflow and return formatted Markdown output.
    
    Args:
        session_id: Existing session identifier
        program_numbers: List of programs to export
        gdm: GrantDiscoveryModule instance
        
    Returns:
        Formatted Markdown string with export package
    """
    result = execute_export(session_id, program_numbers, gdm)
    return _format_export_markdown(result)


# Markdown formatting functions

def _format_discovery_markdown(result: Dict[str, Any]) -> str:
    """Format discovery results as Markdown."""
    if result.get("status") != "success":
        return f"# Error\n\n{result.get('message', 'Unknown error')}"
    
    md = "# Grant Discovery Results\n\n"
    md += f"**Session ID:** `{result['session_id']}`\n\n"
    
    # Summary
    summary = result.get("summary", {})
    md += "## Summary\n\n"
    md += f"- **Total Programs Found:** {summary.get('total_programs_found', 0)}\n"
    
    top_match = summary.get('top_match')
    if top_match:
        md += f"- **Top Match:** {top_match['program_title']} (Score: {top_match['relevance_score']})\n\n"
    
    # Results
    md += "## Discovered Programs\n\n"
    for idx, program in enumerate(result.get("discovery_results", []), 1):
        md += f"### {idx}. {program['program_title']}\n\n"
        md += f"- **Program Number:** {program['program_number']}\n"
        md += f"- **Department:** {program['department']}\n"
        md += f"- **Relevance Score:** {program['relevance_score']}\n"
        md += f"- **Funding Range:** ${program['funding_range'][0]:,} - ${program['funding_range'][1]:,}\n\n"
    
    # Next Steps
    md += "## Recommended Next Steps\n\n"
    for step in result.get("next_steps", []):
        md += f"- **{step['action']}:** {step['description']}\n"
    
    return md


def _format_deep_dive_markdown(result: Dict[str, Any]) -> str:
    """Format deep-dive results as Markdown."""
    if result.get("status") != "success":
        return f"# Error\n\n{result.get('message', 'Unknown error')}"
    
    analysis = result.get("analysis", {})
    
    md = f"# Program Analysis: {analysis.get('program_title')}\n\n"
    md += f"**Program Number:** {analysis.get('program_number')}\n"
    md += f"**Department:** {analysis.get('department')}\n"
    md += f"**Cached:** {'Yes' if result.get('cached') else 'No'}\n\n"
    
    # Complexity
    complexity = analysis.get("complexity", {})
    md += "## Application Complexity\n\n"
    md += f"- **Level:** {complexity.get('level', 'unknown').title()}\n"
    md += f"- **Estimated Hours:** {complexity.get('estimated_hours', 0)}\n"
    md += f"- **Recommendation:** {complexity.get('recommendation', 'N/A')}\n\n"
    
    # Competition
    competition = analysis.get("competition", {})
    md += "## Competition Analysis\n\n"
    md += f"- **Award Rate:** {competition.get('award_rate', 0)}%\n"
    md += f"- **Assessment:** {competition.get('assessment', 'N/A')}\n\n"
    
    # Strategic Fit
    strategic_fit = analysis.get("strategic_fit")
    if strategic_fit and strategic_fit.get("in_discovery_results"):
        md += "## Strategic Fit\n\n"
        md += f"- **Original Rank:** #{strategic_fit.get('original_rank')}\n"
        md += f"- **Relevance Score:** {strategic_fit.get('relevance_score')}\n"
        md += f"- **Assessment:** {strategic_fit.get('assessment')}\n\n"
    
    return md


def _format_strategy_markdown(result: Dict[str, Any]) -> str:
    """Format strategy results as Markdown."""
    if result.get("status") != "success":
        return f"# Error\n\n{result.get('message', 'Unknown error')}"
    
    strategy = result.get("strategy", {})
    
    md = "# Multi-Program Application Strategy\n\n"
    md += f"**Program Count:** {result.get('program_count', 0)}\n\n"
    md += f"## Executive Summary\n\n{strategy.get('executive_summary', '')}\n\n"
    
    # Timeline
    timeline = strategy.get("optimized_timeline", {})
    md += "## Optimized Timeline\n\n"
    md += f"**Total Duration:** {timeline.get('total_duration_weeks', 0)} weeks\n\n"
    
    for item in timeline.get("program_timelines", []):
        md += f"- **{item['program_title']}:** {item['start_date']} to {item['end_date']}\n"
    
    md += "\n## Resource Requirements\n\n"
    resources = strategy.get("resource_allocation", {})
    md += f"**Total Estimated Hours:** {resources.get('total_estimated_hours', 0)}\n\n"
    
    return md


def _format_similar_programs_markdown(result: Dict[str, Any]) -> str:
    """Format similar programs results as Markdown."""
    if result.get("status") != "success":
        return f"# Error\n\n{result.get('message', 'Unknown error')}"
    
    base = result.get("base_program", {})
    md = f"# Similar Programs to: {base.get('program_title')}\n\n"
    
    summary = result.get("summary", {})
    md += "## Summary\n\n"
    md += f"- **Total Similar Programs:** {summary.get('total_similar_programs', 0)}\n"
    md += f"- **High Synergy Programs:** {summary.get('high_synergy_programs', 0)}\n"
    md += f"- **Expansion Opportunities:** {summary.get('expansion_opportunities', 0)}\n\n"
    
    md += "## Similar Programs\n\n"
    for program in result.get("similar_programs", []):
        md += f"### {program['program_title']}\n\n"
        md += f"- **Program Number:** {program['program_number']}\n"
        md += f"- **Classification:** {program['classification']}\n"
        md += f"- **Similarity Score:** {program['similarity_score']}\n\n"
    
    return md


def _format_export_markdown(result: Dict[str, Any]) -> str:
    """Format export results as Markdown."""
    if result.get("status") != "success":
        return f"# Error\n\n{result.get('message', 'Unknown error')}"
    
    export_package = result.get("export_package", {})
    
    md = "# Grant Discovery Export Package\n\n"
    md += f"**Session ID:** {result.get('session_id')}\n\n"
    md += f"## {result.get('completion_message', 'Export complete')}\n\n"
    
    journey = export_package.get("journey_summary", {})
    md += "## Journey Summary\n\n"
    session_overview = journey.get("session_overview", {})
    md += f"- **Total Workflows:** {session_overview.get('total_workflows_executed', 0)}\n"
    
    metrics = journey.get("discovery_metrics", {})
    md += f"- **Programs Discovered:** {metrics.get('programs_discovered', 0)}\n"
    md += f"- **Programs Analyzed:** {metrics.get('programs_analyzed', 0)}\n\n"
    
    md += "## Export Contents\n\n"
    md += "- Program Profiles\n"
    md += "- Portfolio Analysis\n"
    md += "- Coordinated Timeline\n"
    md += "- Resource Requirements\n"
    md += "- Application Checklists\n"
    md += "- Success Strategies\n\n"
    
    return md

