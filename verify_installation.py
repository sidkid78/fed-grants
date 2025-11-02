"""
Installation Verification Script

Run this script to verify that the Grant Discovery System is properly installed
and all components are working correctly.
"""

import sys
from pathlib import Path


def print_status(message, status):
    """Print colored status message."""
    colors = {
        "success": "\033[92m✓\033[0m",
        "error": "\033[91m✗\033[0m",
        "warning": "\033[93m⚠\033[0m",
        "info": "\033[94mℹ\033[0m"
    }
    print(f"{colors.get(status, '')} {message}")


def verify_structure():
    """Verify project structure."""
    print("\n" + "=" * 60)
    print("Verifying Project Structure")
    print("=" * 60)
    
    required_files = [
        "app/models/context.py",
        "app/core/module.py",
        "app/core/context_manager.py",
        "app/workflows/discovery.py",
        "app/workflows/deep_dive.py",
        "app/workflows/strategy.py",
        "app/workflows/similar_programs.py",
        "app/workflows/export.py",
        "app/services/scoring.py",
        "app/api/interface.py",
        "app/api/server.py",
        "data/sample_programs.csv",
        "requirements.txt",
        "README.md"
    ]
    
    all_exist = True
    for file_path in required_files:
        exists = Path(file_path).exists()
        status = "success" if exists else "error"
        print_status(f"{file_path}", status)
        if not exists:
            all_exist = False
    
    return all_exist


def verify_imports():
    """Verify that all modules can be imported."""
    print("\n" + "=" * 60)
    print("Verifying Module Imports")
    print("=" * 60)
    
    modules = [
        ("app.models.context", "GrantDiscoveryContext"),
        ("app.core.module", "GrantDiscoveryModule"),
        ("app.core.context_manager", "create_context"),
        ("app.workflows.discovery", "execute_grant_discovery"),
        ("app.workflows.deep_dive", "execute_deep_dive"),
        ("app.workflows.strategy", "execute_application_strategy"),
        ("app.workflows.similar_programs", "execute_similar_programs"),
        ("app.workflows.export", "execute_export"),
        ("app.services.scoring", "calculate_relevance_score"),
        ("app.api.interface", "handle_grant_discovery_workflow"),
    ]
    
    all_imported = True
    for module_name, class_name in modules:
        try:
            module = __import__(module_name, fromlist=[class_name])
            getattr(module, class_name)
            print_status(f"{module_name}.{class_name}", "success")
        except Exception as e:
            print_status(f"{module_name}.{class_name} - {str(e)}", "error")
            all_imported = False
    
    return all_imported


def verify_dependencies():
    """Verify that required dependencies are installed."""
    print("\n" + "=" * 60)
    print("Verifying Dependencies")
    print("=" * 60)
    
    dependencies = [
        "pandas",
        "fastapi",
        "uvicorn",
        "pydantic",
        "pytest"
    ]
    
    all_installed = True
    for dep in dependencies:
        try:
            __import__(dep)
            print_status(f"{dep}", "success")
        except ImportError:
            print_status(f"{dep}", "error")
            all_installed = False
    
    return all_installed


def verify_basic_functionality():
    """Test basic functionality."""
    print("\n" + "=" * 60)
    print("Testing Basic Functionality")
    print("=" * 60)
    
    try:
        # Test context creation
        from app.core.context_manager import create_context, get_context
        
        profile = {
            "organization_type": "nonprofit",
            "sector": "healthcare",
            "location": "Test",
            "funding_range": [0, 100000]
        }
        
        context = create_context(profile)
        print_status("Create context", "success")
        
        retrieved = get_context(context.session_id)
        if retrieved:
            print_status("Retrieve context", "success")
        else:
            print_status("Retrieve context", "error")
            return False
        
        # Test module initialization
        from app.core.module import GrantDiscoveryModule
        import pandas as pd
        
        # Create minimal test dataset
        test_data = pd.DataFrame({
            'program_number': ['TEST-001'],
            'program_title': ['Test Program'],
            'department': ['Test Dept'],
            'description': ['test description'],
            'objectives': ['test objectives'],
            'eligibility': ['test eligibility'],
            'application_process': ['test process'],
            'requirements': ['test requirements'],
            'deadline_info': ['test deadline'],
            'location_focus': ['National'],
            'min_funding': [10000],
            'max_funding': [50000],
            'is_active': [True],
            'awards_made': [10],
            'applications_received': [50]
        })
        
        gdm = GrantDiscoveryModule(dataset=test_data)
        print_status("Initialize GrantDiscoveryModule", "success")
        
        # Test discovery
        from app.workflows.discovery import execute_grant_discovery
        
        result = execute_grant_discovery(profile, gdm)
        if result.get("status") == "success":
            print_status("Execute discovery workflow", "success")
        else:
            print_status("Execute discovery workflow", "error")
            return False
        
        return True
        
    except Exception as e:
        print_status(f"Basic functionality test failed: {str(e)}", "error")
        return False


def verify_sample_data():
    """Verify sample data can be loaded."""
    print("\n" + "=" * 60)
    print("Verifying Sample Data")
    print("=" * 60)
    
    try:
        import pandas as pd
        
        data_path = Path("data/sample_programs.csv")
        if not data_path.exists():
            print_status("Sample data file not found", "error")
            return False
        
        df = pd.read_csv(data_path)
        print_status(f"Loaded {len(df)} sample programs", "success")
        
        required_columns = [
            'program_number', 'program_title', 'department',
            'description', 'eligibility', 'min_funding', 'max_funding'
        ]
        
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            print_status(f"Missing columns: {missing_cols}", "error")
            return False
        
        print_status("All required columns present", "success")
        return True
        
    except Exception as e:
        print_status(f"Sample data verification failed: {str(e)}", "error")
        return False


def main():
    """Run all verification checks."""
    print("\n" + "=" * 60)
    print("Grant Discovery System - Installation Verification")
    print("=" * 60)
    
    results = {
        "Structure": verify_structure(),
        "Dependencies": verify_dependencies(),
        "Imports": verify_imports(),
        "Sample Data": verify_sample_data(),
        "Functionality": verify_basic_functionality()
    }
    
    print("\n" + "=" * 60)
    print("Verification Summary")
    print("=" * 60)
    
    for check, passed in results.items():
        status = "success" if passed else "error"
        print_status(f"{check:20} {'PASSED' if passed else 'FAILED'}", status)
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 60)
    if all_passed:
        print_status("✓ All verification checks passed!", "success")
        print_status("  System is ready to use!", "info")
        print("\nNext steps:")
        print("  1. Run the API server: python main.py")
        print("  2. Run examples: python examples/basic_usage.py")
        print("  3. Run tests: pytest")
    else:
        print_status("✗ Some verification checks failed", "error")
        print_status("  Please review the errors above", "warning")
        sys.exit(1)
    
    print("=" * 60)


if __name__ == "__main__":
    main()

