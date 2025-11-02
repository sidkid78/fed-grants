"""
Explore the SAM.gov data structure
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import pandas as pd

# Try different encodings
encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']

for encoding in encodings:
    try:
        print(f"\n{'='*60}")
        print(f"Trying encoding: {encoding}")
        print('='*60)
        
        df = pd.read_csv(
            'data/AssistanceListings_GrantsGov_PUBLIC_DAILY_20251001.csv',
            nrows=3,
            encoding=encoding
        )
        
        print(f"✓ Success with {encoding}!")
        print(f"\nDataset shape: {df.shape}")
        print(f"Total columns: {len(df.columns)}")
        
        print("\nAll columns:")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i:2d}. {col}")
        
        print("\n" + "="*60)
        print("First record sample:")
        print("="*60)
        first_row = df.iloc[0]
        for col in df.columns[:15]:  # Show first 15 columns
            value = first_row[col]
            if pd.notna(value):
                print(f"{col:40s}: {str(value)[:80]}")
        
        break
        
    except UnicodeDecodeError as e:
        print(f"✗ Failed with {encoding}: {str(e)[:100]}")
        continue
    except Exception as e:
        print(f"✗ Error with {encoding}: {str(e)[:100]}")
        continue
else:
    print("\n❌ Could not read file with any encoding!")

