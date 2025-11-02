"""
Data Adapter for SAM.gov and other data formats

This module provides adapters to work with different data formats,
including the simplified SAM.gov export format.
"""

import pandas as pd
from typing import Dict, Any, Optional


class SAMDataAdapter:
    """
    Adapter for SAM.gov assistance listings data.
    
    Converts the simple 6-column SAM.gov format into the richer format
    expected by the GrantDiscoveryModule.
    """
    
    # Mapping of SAM.gov columns to our internal format
    COLUMN_MAPPING = {
        'Program Number': 'program_number',
        'Program Title': 'program_title',
        'Agency': 'department',
        'Parent Shortname': 'parent_agency',
        'Published Date': 'published_date',
        'URL': 'program_url'
    }
    
    def __init__(self, sam_dataframe: pd.DataFrame):
        """
        Initialize adapter with SAM.gov data.
        
        Args:
            sam_dataframe: DataFrame loaded from SAM.gov CSV
        """
        self.raw_df = sam_dataframe
        self.adapted_df = None
    
    def adapt(self) -> pd.DataFrame:
        """
        Adapt SAM.gov data to internal format.
        
        Returns:
            DataFrame with columns expected by GrantDiscoveryModule
        """
        # Rename columns
        df = self.raw_df.rename(columns=self.COLUMN_MAPPING)
        
        # Add required columns with default/derived values
        df['description'] = df['program_title'] + ' - Federal assistance program'
        df['objectives'] = 'Federal assistance program objectives. Visit program URL for details.'
        
        # Infer eligibility from common patterns
        df['eligibility'] = df.apply(self._infer_eligibility, axis=1)
        
        # Set default application process
        df['application_process'] = 'Refer to program guidelines at SAM.gov'
        df['requirements'] = 'Review specific requirements at program URL'
        df['deadline_info'] = 'Check SAM.gov for current deadlines'
        
        # Set location focus
        df['location_focus'] = 'National (unless specified in program details)'
        
        # Default funding amounts (will need manual update or API fetch)
        df['min_funding'] = 0
        df['max_funding'] = 0
        
        # Program activity status
        df['is_active'] = True
        
        # Competition metrics (unknown from basic SAM data)
        df['awards_made'] = 0
        df['applications_received'] = 0
        
        self.adapted_df = df
        return df
    
    def _infer_eligibility(self, row: pd.Series) -> str:
        """
        Infer eligibility based on program title and agency.
        
        This is a heuristic approach - actual eligibility should be
        verified from the program URL.
        """
        title = str(row.get('program_title', '')).lower()
        
        # Common eligibility patterns
        if any(word in title for word in ['research', 'innovation', 'development']):
            return 'Universities, research institutions, and eligible organizations'
        elif any(word in title for word in ['education', 'school', 'student']):
            return 'Educational institutions, schools, and related organizations'
        elif any(word in title for word in ['rural', 'agriculture', 'farm']):
            return 'Rural communities, farmers, and agricultural organizations'
        elif any(word in title for word in ['health', 'medical', 'hospital']):
            return 'Healthcare providers, hospitals, and health organizations'
        elif any(word in title for word in ['community', 'local', 'municipal']):
            return 'State and local governments, community organizations'
        else:
            return 'Eligible organizations - refer to program details'
    
    def get_full_dataset(self) -> pd.DataFrame:
        """
        Get the fully adapted dataset ready for GrantDiscoveryModule.
        
        Returns:
            DataFrame with all required columns
        """
        if self.adapted_df is None:
            self.adapt()
        
        return self.adapted_df
    
    def save_adapted_data(self, output_path: str):
        """
        Save adapted data to CSV for reuse.
        
        Args:
            output_path: Path to save the adapted CSV
        """
        if self.adapted_df is None:
            self.adapt()
        
        self.adapted_df.to_csv(output_path, index=False)
        print(f"✓ Adapted data saved to: {output_path}")


def load_sam_data(file_path: str, encoding: str = None) -> pd.DataFrame:
    """
    Load and adapt SAM.gov data for use with GrantDiscoveryModule.
    
    Args:
        file_path: Path to SAM.gov CSV file
        encoding: File encoding (default: auto-detect)
        
    Returns:
        Adapted DataFrame ready for GrantDiscoveryModule
        
    Example:
        >>> df = load_sam_data('data/sam_export.csv')
        >>> gdm = GrantDiscoveryModule(dataset=df)
    """
    print(f"Loading SAM.gov data from: {file_path}")
    
    # Try different encodings if not specified
    if encoding is None:
        encodings_to_try = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        raw_df = None
        
        for enc in encodings_to_try:
            try:
                raw_df = pd.read_csv(file_path, encoding=enc, encoding_errors='replace')
                print(f"✓ Loaded with {enc} encoding")
                break
            except Exception as e:
                continue
        
        if raw_df is None:
            raise ValueError(f"Could not read file with any encoding: {file_path}")
    else:
        raw_df = pd.read_csv(file_path, encoding=encoding, encoding_errors='replace')
    
    print(f"✓ Loaded {len(raw_df)} programs")
    
    adapter = SAMDataAdapter(raw_df)
    adapted_df = adapter.adapt()
    print(f"✓ Adapted to internal format")
    
    return adapted_df


def detect_data_format(df: pd.DataFrame) -> str:
    """
    Detect whether data is SAM.gov format or internal format.
    
    Args:
        df: DataFrame to check
        
    Returns:
        'sam' or 'internal'
    """
    sam_columns = {'Program Title', 'Program Number', 'Agency'}
    internal_columns = {'program_number', 'program_title', 'description'}
    
    df_columns = set(df.columns)
    
    if sam_columns.issubset(df_columns):
        return 'sam'
    elif internal_columns.issubset(df_columns):
        return 'internal'
    else:
        return 'unknown'


def auto_load_data(file_path: str, encoding: str = 'utf-8') -> pd.DataFrame:
    """
    Automatically detect format and load data.
    
    Args:
        file_path: Path to CSV file
        encoding: File encoding
        
    Returns:
        DataFrame ready for GrantDiscoveryModule
    """
    df = pd.read_csv(file_path, encoding=encoding)
    data_format = detect_data_format(df)
    
    if data_format == 'sam':
        print("Detected SAM.gov format - adapting...")
        adapter = SAMDataAdapter(df)
        return adapter.adapt()
    elif data_format == 'internal':
        print("Detected internal format - using directly...")
        return df
    else:
        print("Warning: Unknown data format - attempting to use as-is...")
        return df

