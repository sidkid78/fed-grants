"""
Basic usage examples for the Grant Discovery System

This script demonstrates how to use the Grant Discovery System
through its various workflows.
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.core.module import GrantDiscoveryModule
from app.api.interface import handle_grant_discovery_workflow


def example_complete_workflow():
    """
    Example of a complete workflow from discovery to export.
    """
    # Initialize the module
    gdm = GrantDiscoveryModule(dataset_path="data/sample_programs.csv")
    
    # Step 1: Discovery
    print("=" * 60)
    print("STEP 1: Grant Discovery")
    print("=" * 60)
    
    applicant_profile = {
        "organization_type": "nonprofit",
        "sector": "healthcare",
        "location": "California",
        "funding_range": [500000, 2000000]
    }
    
    discovery_result = handle_grant_discovery_workflow(
        workflow="Discovery",
        gdm=gdm,
        applicant_profile=applicant_profile
    )
    
    if discovery_result["status"] == "success":
        print(f"Session ID: {discovery_result['session_id']}")
        print(f"Programs found: {len(discovery_result['discovery_results'])}")
        print("\nTop 3 matches:")
        for i, program in enumerate(discovery_result['discovery_results'][:3], 1):
            print(f"{i}. {program['program_title']} (Score: {program['relevance_score']})")
        
        session_id = discovery_result['session_id']
        
        # Step 2: Deep Dive on top program
        print("\n" + "=" * 60)
        print("STEP 2: Deep-Dive Analysis")
        print("=" * 60)
        
        top_program = discovery_result['discovery_results'][0]
        
        deep_dive_result = handle_grant_discovery_workflow(
            workflow="DeepDive",
            gdm=gdm,
            session_id=session_id,
            program_number=top_program['program_number']
        )
        
        if deep_dive_result["status"] == "success":
            analysis = deep_dive_result['analysis']
            print(f"Program: {analysis['program_title']}")
            print(f"Complexity: {analysis['complexity']['level']}")
            print(f"Estimated hours: {analysis['complexity']['estimated_hours']}")
            print(f"Competition: {analysis['competition']['assessment']}")
        
        # Step 3: Find Similar Programs
        print("\n" + "=" * 60)
        print("STEP 3: Similar Programs")
        print("=" * 60)
        
        similar_result = handle_grant_discovery_workflow(
            workflow="SimilarPrograms",
            gdm=gdm,
            session_id=session_id,
            base_program_number=top_program['program_number']
        )
        
        if similar_result["status"] == "success":
            print(f"Similar programs found: {len(similar_result['similar_programs'])}")
            for program in similar_result['similar_programs'][:3]:
                print(f"- {program['program_title']} (Classification: {program['classification']})")
        
        # Step 4: Application Strategy
        print("\n" + "=" * 60)
        print("STEP 4: Application Strategy")
        print("=" * 60)
        
        # Select top 3 programs for strategy
        top_3_programs = [p['program_number'] for p in discovery_result['discovery_results'][:3]]
        
        strategy_result = handle_grant_discovery_workflow(
            workflow="Strategy",
            gdm=gdm,
            session_id=session_id,
            program_numbers=top_3_programs
        )
        
        if strategy_result["status"] == "success":
            strategy = strategy_result['strategy']
            print(f"Strategy developed for {len(top_3_programs)} programs")
            print(f"Total duration: {strategy['optimized_timeline']['total_duration_weeks']} weeks")
            print(f"Total hours: {strategy['resource_allocation']['total_estimated_hours']}")
        
        # Step 5: Export
        print("\n" + "=" * 60)
        print("STEP 5: Export Package")
        print("=" * 60)
        
        export_result = handle_grant_discovery_workflow(
            workflow="Export",
            gdm=gdm,
            session_id=session_id,
            program_numbers=top_3_programs
        )
        
        if export_result["status"] == "success":
            print("Export package generated successfully!")
            print(f"Programs included: {export_result['export_package']['metadata']['program_count']}")
            print(f"Message: {export_result['completion_message']}")
    
    else:
        print(f"Error: {discovery_result.get('message', 'Unknown error')}")


def example_simple_discovery():
    """
    Simple example of just running discovery.
    """
    print("Simple Discovery Example")
    print("=" * 60)
    
    gdm = GrantDiscoveryModule(dataset_path="data/sample_programs.csv")
    
    applicant_profile = {
        "organization_type": "nonprofit",
        "sector": "education",
        "location": "New York",
        "funding_range": [100000, 500000]
    }
    
    result = handle_grant_discovery_workflow(
        workflow="Discovery",
        gdm=gdm,
        applicant_profile=applicant_profile
    )
    
    if result["status"] == "success":
        print(f"Found {len(result['discovery_results'])} matching programs")
        print("\nTop match:")
        top = result['discovery_results'][0]
        print(f"- {top['program_title']}")
        print(f"- Department: {top['department']}")
        print(f"- Score: {top['relevance_score']}")
        print(f"- Funding: ${top['funding_range'][0]:,} - ${top['funding_range'][1]:,}")


def main():
    """Main function to run all examples."""
    print("Grant Discovery System - Usage Examples\n")
    
    # Run simple example
    example_simple_discovery()
    
    print("\n\n")
    
    # Run complete workflow
    example_complete_workflow()


if __name__ == "__main__":
    main()

