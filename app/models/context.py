"""
Grant Discovery Context Data Structures

This module defines the core data structures for maintaining session state
and context across the grant discovery workflow system.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from datetime import datetime


# --- Type Aliases for Clarity and Consistency ---

# Represents the user's organizational details (type, sector, location, funding needs).
Profile = Dict[str, Any]

# Represents a single result from the initial discovery phase (includes program details and relevance score).
ProgramResult = Dict[str, Any]

# Represents the cache of detailed analyses, keyed by program number (str).
AnalysisCache = Dict[str, Dict[str, Any]]

# Represents a chronological log entry for a workflow execution step.
WorkflowLogEntry = Dict[str, Any]


@dataclass
class GrantDiscoveryContext:
    """
    Core dataclass for maintaining persistent session state across workflows.
    
    This class serves as the "memory" of a user's grant discovery journey,
    storing all relevant data from initial discovery through final export.
    
    Attributes:
        session_id: Unique identifier for the entire discovery session
        applicant_profile: User's organizational profile (type, sector, location, funding needs)
        discovery_results: List of grant programs found during initial discovery
        analyzed_programs: Cache of detailed program analyses (keyed by program number)
        workflow_history: Chronological log of workflow execution steps
        last_updated: ISO format timestamp of last context modification
    """
    
    session_id: str
    applicant_profile: Profile = field(default_factory=dict)
    discovery_results: List[ProgramResult] = field(default_factory=list)
    analyzed_programs: AnalysisCache = field(default_factory=dict)
    workflow_history: List[WorkflowLogEntry] = field(default_factory=list)
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def update_timestamp(self) -> None:
        """Update the last_updated timestamp to current UTC time."""
        self.last_updated = datetime.utcnow().isoformat()
    
    def add_workflow_entry(self, workflow_type: str, status: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Add an entry to the workflow history log.
        
        Args:
            workflow_type: Type of workflow executed (e.g., 'Discovery', 'DeepDive')
            status: Execution status (e.g., 'success', 'error')
            metadata: Additional information about the workflow execution
        """
        entry: WorkflowLogEntry = {
            "timestamp": datetime.utcnow().isoformat(),
            "workflow_type": workflow_type,
            "status": status,
            "metadata": metadata or {}
        }
        self.workflow_history.append(entry)
        self.update_timestamp()
    
    def cache_program_analysis(self, program_number: str, analysis: Dict[str, Any]) -> None:
        """
        Cache a program analysis to avoid redundant processing.
        
        Args:
            program_number: Unique identifier for the program
            analysis: Complete analysis results for the program
        """
        self.analyzed_programs[program_number] = analysis
        self.update_timestamp()
    
    def get_cached_analysis(self, program_number: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a cached program analysis if it exists.
        
        Args:
            program_number: Unique identifier for the program
            
        Returns:
            The cached analysis or None if not found
        """
        return self.analyzed_programs.get(program_number)
    
    def get_top_discoveries(self, limit: int = 5) -> List[ProgramResult]:
        """
        Get the top N programs from discovery results.
        
        Args:
            limit: Maximum number of results to return
            
        Returns:
            List of top program results sorted by relevance score
        """
        sorted_results = sorted(
            self.discovery_results,
            key=lambda x: x.get('relevance_score', 0),
            reverse=True
        )
        return sorted_results[:limit]
    
    def get_program_rank(self, program_number: str) -> Optional[int]:
        """
        Get the rank of a program in the original discovery results.
        
        Args:
            program_number: Unique identifier for the program
            
        Returns:
            The rank (1-indexed) or None if not found
        """
        for idx, result in enumerate(self.discovery_results, start=1):
            if result.get('program_number') == program_number:
                return idx
        return None
    
    def get_workflow_summary(self) -> Dict[str, Any]:
        """
        Generate a summary of the workflow journey.
        
        Returns:
            Dictionary containing workflow statistics and progression
        """
        workflow_counts = {}
        for entry in self.workflow_history:
            wf_type = entry.get('workflow_type', 'unknown')
            workflow_counts[wf_type] = workflow_counts.get(wf_type, 0) + 1
        
        return {
            "session_id": self.session_id,
            "total_workflows_executed": len(self.workflow_history),
            "workflow_breakdown": workflow_counts,
            "programs_discovered": len(self.discovery_results),
            "programs_analyzed": len(self.analyzed_programs),
            "last_updated": self.last_updated
        }

