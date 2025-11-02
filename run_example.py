"""
Convenience script to run examples with proper Python path
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Now run the example
if __name__ == "__main__":
    from examples.basic_usage import main
    main()

