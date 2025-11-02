"""
Grant Discovery Module

This is the central class that encapsulates all system logic and resources
for the Integrated Contextual Grant Discovery System.
"""

import pandas as pd
from typing import Dict, List, Any, Optional
from pathlib import Path

from app.models.context import GrantDiscoveryContext
from app.services.scoring import (
    calculate_relevance_score,
    assess_complexity,
    extract_deadlines,
    extract_eligibility_requirements,
    calculate_competition_score,
    SECTOR_MAPPINGS,
    RELEVANCE_WEIGHTS
)


class GrantDiscoveryModule:
    """
    Central module for grant discovery and analysis operations.
    
    This class manages the federal assistance dataset and provides methods
    for executing all five integrated workflows.
    
    Attributes:
        dataset: Pandas DataFrame containing federal assistance programs
        relevance_scoring_weights: Dictionary of scoring weights
        sector_mappings: Dictionary mapping sectors to keywords
    """
    
    def __init__(self, dataset_path: Optional[str] = None, dataset: Optional[pd.DataFrame] = None):
        """
        Initialize the GrantDiscoveryModule.
        
        Args:
            dataset_path: Path to the federal assistance CSV file
            dataset: Optional pre-loaded DataFrame (for testing)
        """
        if dataset is not None:
            self.dataset = dataset
        elif dataset_path and Path(dataset_path).exists():
            self.dataset = pd.read_csv(dataset_path)
        else:
            # Initialize with empty DataFrame with expected columns
            self.dataset = self._create_empty_dataset()
        
        # Shared resources
        self.relevance_scoring_weights = RELEVANCE_WEIGHTS
        self.sector_mappings = SECTOR_MAPPINGS
    
    def _create_empty_dataset(self) -> pd.DataFrame:
        """Create an empty DataFrame with expected columns."""
        return pd.DataFrame(columns=[
            'program_number', 'program_title', 'department', 'description',
            'objectives', 'eligibility', 'application_process', 'requirements',
            'deadline_info', 'location_focus', 'min_funding', 'max_funding',
            'is_active', 'awards_made', 'applications_received'
        ])
    
    def discover_grants(
        self,
        context: GrantDiscoveryContext,
        top_n: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Perform initial grant discovery based on applicant profile.
        
        Args:
            context: The session context containing applicant profile
            top_n: Number of top results to return
            
        Returns:
            List of discovered programs with relevance scores
        """
        applicant_profile = context.applicant_profile
        results = []
        
        for idx, row in self.dataset.iterrows():
            program_data = row.to_dict()
            
            # Calculate relevance score
            total_score, component_scores = calculate_relevance_score(
                applicant_profile, program_data
            )
            
            result = {
                "program_number": program_data.get("program_number"),
                "program_title": program_data.get("program_title"),
                "department": program_data.get("department"),
                "relevance_score": round(total_score, 3),
                "component_scores": {
                    k: round(v, 3) for k, v in component_scores.items()
                },
                "funding_range": [
                    program_data.get("min_funding", 0),
                    program_data.get("max_funding", 0)
                ],
                "is_active": program_data.get("is_active", True)
            }
            
            results.append(result)
        
        # Sort by relevance score
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        # Update context with discovery results
        context.discovery_results = results[:top_n]
        
        return results[:top_n]
    
    def analyze_program(
        self,
        program_number: str,
        context: Optional[GrantDiscoveryContext] = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive deep-dive analysis of a single program.
        
        Args:
            program_number: Unique identifier for the program
            context: Optional session context for personalized insights
            
        Returns:
            Comprehensive analysis dictionary
        """
        # Find program in dataset
        program_row = self.dataset[self.dataset['program_number'] == program_number]
        
        if program_row.empty:
            return {
                "status": "error",
                "message": f"Program {program_number} not found"
            }
        
        program_data = program_row.iloc[0].to_dict()
        
        # Perform analysis
        analysis = {
            "program_number": program_number,
            "program_title": program_data.get("program_title"),
            "department": program_data.get("department"),
            "overview": {
                "description": program_data.get("description"),
                "objectives": program_data.get("objectives")
            },
            "eligibility": self._analyze_eligibility(program_data),
            "funding": self._analyze_funding(program_data),
            "complexity": self._analyze_complexity(program_data),
            "competition": self._analyze_competition(program_data),
            "deadlines": extract_deadlines(program_data),
            "strategic_fit": None
        }
        
        # Add strategic fit if context provided
        if context:
            analysis["strategic_fit"] = self._assess_strategic_fit(
                program_number, context
            )
        
        return analysis
    
    def _analyze_eligibility(self, program_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze eligibility requirements."""
        requirements = extract_eligibility_requirements(program_data)
        
        return {
            "raw_text": program_data.get("eligibility", ""),
            "extracted_requirements": requirements,
            "key_restrictions": self._identify_key_restrictions(program_data)
        }
    
    def _identify_key_restrictions(self, program_data: Dict[str, Any]) -> List[str]:
        """Identify key eligibility restrictions."""
        eligibility_text = program_data.get("eligibility", "").lower()
        restrictions = []
        
        restriction_keywords = {
            "must be": "mandatory requirement",
            "only": "exclusive eligibility",
            "must have": "prerequisite requirement",
            "required": "required qualification"
        }
        
        for keyword, description in restriction_keywords.items():
            if keyword in eligibility_text:
                restrictions.append(description)
        
        return restrictions
    
    def _analyze_funding(self, program_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze funding characteristics."""
        return {
            "min_amount": program_data.get("min_funding", 0),
            "max_amount": program_data.get("max_funding", 0),
            "average_award": program_data.get("average_award", None),
            "total_available": program_data.get("total_funding_available", None),
            "matching_required": "match" in program_data.get("requirements", "").lower()
        }
    
    def _analyze_complexity(self, program_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze application complexity."""
        level, score, indicators = assess_complexity(program_data)
        
        return {
            "level": level,
            "score": score,
            "indicators": indicators,
            "estimated_hours": score * 20,  # Rough estimate: 20 hours per complexity point
            "recommendation": self._get_complexity_recommendation(level)
        }
    
    def _get_complexity_recommendation(self, level: str) -> str:
        """Get recommendation based on complexity level."""
        recommendations = {
            "simple": "Can be completed with minimal resources. Suitable for first-time applicants.",
            "moderate": "Requires dedicated staff time and basic grant writing experience.",
            "complex": "Requires experienced grant writer and significant organizational commitment.",
            "very_complex": "Requires expert grant writing team and substantial organizational resources."
        }
        return recommendations.get(level, "")
    
    def _analyze_competition(self, program_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze competition level."""
        competition_score = calculate_competition_score(program_data)
        
        awards_made = program_data.get("awards_made", 0)
        applications = program_data.get("applications_received", 0)
        award_rate = (awards_made / applications * 100) if applications > 0 else 0
        
        return {
            "award_rate": round(award_rate, 2),
            "awards_made": awards_made,
            "applications_received": applications,
            "competition_score": round(competition_score, 3),
            "assessment": self._get_competition_assessment(award_rate)
        }
    
    def _get_competition_assessment(self, award_rate: float) -> str:
        """Get competition assessment based on award rate."""
        if award_rate >= 50:
            return "Low competition - High success rate"
        elif award_rate >= 25:
            return "Moderate competition - Good chances with strong application"
        elif award_rate >= 10:
            return "High competition - Requires excellent application"
        else:
            return "Very high competition - Extremely selective"
    
    def _assess_strategic_fit(
        self,
        program_number: str,
        context: GrantDiscoveryContext
    ) -> Dict[str, Any]:
        """
        Assess strategic fit using context-aware data.
        
        Args:
            program_number: Program to assess
            context: Session context with discovery results
            
        Returns:
            Strategic fit assessment
        """
        rank = context.get_program_rank(program_number)
        
        if rank is None:
            return {
                "in_discovery_results": False,
                "message": "Program not in original discovery results"
            }
        
        # Find the program in discovery results
        program_result = next(
            (p for p in context.discovery_results if p["program_number"] == program_number),
            None
        )
        
        if program_result is None:
            return {
                "in_discovery_results": False,
                "message": "Program not in original discovery results"
            }
        
        return {
            "in_discovery_results": True,
            "original_rank": rank,
            "relevance_score": program_result["relevance_score"],
            "component_scores": program_result["component_scores"],
            "assessment": self._get_strategic_fit_assessment(rank)
        }
    
    def _get_strategic_fit_assessment(self, rank: int) -> str:
        """Get strategic fit assessment based on rank."""
        if rank <= 3:
            return "Top Priority - Excellent strategic fit"
        elif rank <= 5:
            return "High Priority - Strong strategic fit"
        elif rank <= 8:
            return "Medium Priority - Good strategic fit"
        else:
            return "Lower Priority - Consider as backup option"
    
    def find_similar_programs(
        self,
        base_program_number: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find programs similar to a base program.
        
        Args:
            base_program_number: The reference program
            limit: Maximum number of similar programs to return
            
        Returns:
            List of similar programs
        """
        # Find base program
        base_program = self.dataset[
            self.dataset['program_number'] == base_program_number
        ]
        
        if base_program.empty:
            return []
        
        base_dept = base_program.iloc[0]['department']
        base_desc = base_program.iloc[0].get('description', '')
        
        similar = []
        
        for idx, row in self.dataset.iterrows():
            if row['program_number'] == base_program_number:
                continue
            
            # Calculate similarity based on department and keywords
            similarity_score = 0.0
            
            # Same department = high similarity
            if row['department'] == base_dept:
                similarity_score += 0.6
            
            # Keyword overlap
            base_keywords = set(base_desc.lower().split())
            prog_keywords = set(str(row.get('description', '')).lower().split())
            
            if base_keywords and prog_keywords:
                overlap = len(base_keywords & prog_keywords) / len(base_keywords)
                similarity_score += overlap * 0.4
            
            if similarity_score > 0.3:  # Threshold for similarity
                similar.append({
                    "program_number": row['program_number'],
                    "program_title": row['program_title'],
                    "department": row['department'],
                    "similarity_score": round(similarity_score, 3)
                })
        
        # Sort by similarity score
        similar.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        return similar[:limit]
    
    def get_program_by_number(self, program_number: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a program's complete data by its number.
        
        Args:
            program_number: Unique program identifier
            
        Returns:
            Program data dictionary or None if not found
        """
        program_row = self.dataset[self.dataset['program_number'] == program_number]
        
        if program_row.empty:
            return None
        
        return program_row.iloc[0].to_dict()

