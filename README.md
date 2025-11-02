# Integrated Contextual Grant Discovery System

## Overview

The Integrated Contextual Grant Discovery System is a comprehensive software module designed to streamline the discovery, analysis, and application strategy for federal assistance programs. The system's core innovation is its ability to maintain a persistent, shared context across a multi-stage user journey.

## Key Features

- **Context-Aware Workflows**: Maintains session state across multiple workflow stages
- **Intelligent Discovery**: Weighted relevance scoring for grant programs
- **Deep Analysis**: Comprehensive program analysis with caching
- **Strategic Planning**: Multi-program application strategy development
- **Smart Recommendations**: Context-aware next steps and similar program discovery

## Architecture

### Core Components

1. **GrantDiscoveryModule**: Central class encapsulating all system logic and resources
2. **GrantDiscoveryContext**: Dataclass serving as session memory
3. **Context Management**: In-memory session store with unique session IDs
4. **MCP Server Interface**: API layer for client applications
5. **Workflow Router**: Main request router and handler

### Five Integrated Workflows

1. **Grant Discovery**: Initial opportunity identification based on applicant profile
2. **Program Deep-Dive**: Comprehensive analysis of a single grant program
3. **Application Strategy**: Multi-program application planning
4. **Similar Programs**: Expansion of opportunity pipeline
5. **Export Program Profiles**: Consolidated intelligence export

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd fed_grants

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Unix/MacOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

```python
from app.core.module import GrantDiscoveryModule
from app.api.interface import handle_grant_discovery_workflow

# Initialize the module with your dataset
gdm = GrantDiscoveryModule(dataset_path="data/federal_assistance.csv")

# Start a discovery workflow
applicant_profile = {
    "organization_type": "nonprofit",
    "sector": "healthcare",
    "location": "California",
    "funding_range": [50000, 200000]
}

result = handle_grant_discovery_workflow(
    workflow="Discovery",
    gdm=gdm,
    applicant_profile=applicant_profile
)

print(result)
```

## Project Structure

```
fed_grants/
├── app/
│   ├── models/          # Data structures and schemas
│   ├── core/            # Core business logic
│   ├── workflows/       # Workflow implementations
│   ├── services/        # Utility services
│   └── api/             # API interfaces
├── data/                # Data files
├── tests/               # Test files
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## Configuration

The system uses environment variables for configuration. Create a `.env` file:

```env
DATASET_PATH=data/federal_assistance.csv
SESSION_TIMEOUT=3600
LOG_LEVEL=INFO
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html
```

## API Documentation

### Workflow Types

- `Discovery`: Initial grant discovery
- `DeepDive`: Program analysis
- `Strategy`: Application strategy
- `SimilarPrograms`: Find similar opportunities
- `Export`: Export comprehensive profiles

### Example API Call

```python
# Deep dive on a specific program
result = handle_grant_discovery_workflow(
    workflow="DeepDive",
    gdm=gdm,
    session_id="abc123",
    program_number="10.001"
)
```

## Scoring Methodology

### Relevance Scoring Weights

- **Eligibility Match**: 40%
- **Funding Fit**: 25%
- **Objective Alignment**: 20%
- **Geographic Relevance**: 10%
- **Program Activity**: 5%

### Complexity Assessment

- **Simple** (1): Basic application form
- **Moderate** (2): Detailed application with narrative and budget
- **Complex** (3): Multiple forms and technical proposals
- **Very Complex** (4): Multi-stage process with peer review

## Dependencies

- pandas: Data manipulation
- python-dateutil: Date handling
- pydantic: Data validation
- fastapi: API framework
- uvicorn: ASGI server

## Production Recommendations

1. Replace in-memory context store with Redis or database
2. Implement comprehensive error handling
3. Add authentication and authorization
4. Use NLP services for semantic matching
5. Add monitoring and logging
6. Implement rate limiting

## Version

- **Version**: 1.0.0
- **Last Updated**: 2025-01-24
- **Author**: Federal Assistance Intelligence Team

## License

[Your License Here]

## Support

For questions or support, please contact [your contact information].

