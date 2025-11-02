"""
Example using real SAM.gov data

This demonstrates how to use the Grant Discovery System with
real federal assistance listings from SAM.gov.
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.core.module import GrantDiscoveryModule
from app.api.interface import handle_grant_discovery_workflow
from app.services.data_adapter import load_sam_data


def main():
    """Run discovery with real SAM.gov data."""
    
    print("="*70)
    print("Grant Discovery System - Using Real SAM.gov Data")
    print("="*70)
    
    # Load and adapt SAM.gov data
    print("\n📊 Loading SAM.gov data...")
    sam_file = "data/AssistanceListings_GrantsGov_PUBLIC_DAILY_20251001.csv"
    
    adapted_data = load_sam_data(sam_file)
    print(f"✓ Ready to search {len(adapted_data)} federal programs\n")
    
    # Initialize module with adapted data
    gdm = GrantDiscoveryModule(dataset=adapted_data)
    
    # Example 1: Healthcare nonprofit search
    print("="*70)
    print("Example 1: Healthcare Nonprofit in California")
    print("="*70)
    
    result1 = handle_grant_discovery_workflow(
        workflow="Discovery",
        gdm=gdm,
        applicant_profile={
            "organization_type": "nonprofit",
            "sector": "healthcare",
            "location": "California",
            "funding_range": [100000, 1000000]
        }
    )
    
    if result1["status"] == "success":
        print(f"\n✓ Session ID: {result1['session_id']}")
        print(f"✓ Found {len(result1['discovery_results'])} matching programs\n")
        
        print("Top 5 matches:")
        for i, program in enumerate(result1['discovery_results'][:5], 1):
            print(f"\n{i}. {program['program_title']}")
            print(f"   Program #: {program['program_number']}")
            print(f"   Agency: {program['department']}")
            print(f"   Relevance Score: {program['relevance_score']:.3f}")
        
        # Deep dive on top program
        if result1['discovery_results']:
            top_program = result1['discovery_results'][0]
            print(f"\n{'='*70}")
            print("Analyzing Top Program...")
            print("="*70)
            
            deep_dive = handle_grant_discovery_workflow(
                workflow="DeepDive",
                gdm=gdm,
                session_id=result1['session_id'],
                program_number=top_program['program_number']
            )
            
            if deep_dive["status"] == "success":
                analysis = deep_dive['analysis']
                print(f"\n✓ Program: {analysis['program_title']}")
                print(f"✓ URL: {adapted_data[adapted_data['program_number'] == top_program['program_number']]['program_url'].iloc[0]}")
                print(f"✓ Complexity: {analysis['complexity']['level']}")
                print(f"✓ Estimated Hours: {analysis['complexity']['estimated_hours']}")
    
    # Example 2: Education organization search
    print(f"\n\n{'='*70}")
    print("Example 2: Educational Institution")
    print("="*70)
    
    result2 = handle_grant_discovery_workflow(
        workflow="Discovery",
        gdm=gdm,
        applicant_profile={
            "organization_type": "educational",
            "sector": "education",
            "location": "New York",
            "funding_range": [50000, 500000]
        }
    )
    
    if result2["status"] == "success":
        print(f"\n✓ Found {len(result2['discovery_results'])} education-related programs\n")
        
        print("Top 3 matches:")
        for i, program in enumerate(result2['discovery_results'][:3], 1):
            print(f"{i}. {program['program_title']}")
            print(f"   Score: {program['relevance_score']:.3f}")
    
    # Summary
    print(f"\n\n{'='*70}")
    print("Summary")
    print("="*70)
    print(f"✓ Successfully searched {len(adapted_data)} federal assistance programs")
    print(f"✓ System is working with real SAM.gov data")
    print(f"\n💡 Tip: Visit the program URLs for complete details:")
    print("   - Detailed eligibility requirements")
    print("   - Current funding amounts")
    print("   - Application deadlines")
    print("   - Full program descriptions")
    print("\n📚 Note: This adapter uses heuristics for basic matching.")
    print("   For production use, consider fetching full details via API.")


if __name__ == "__main__":
    main()

