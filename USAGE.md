# Grant Discovery System - Usage Guide

## Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### Running the System

#### Option 1: Using the API Server

```bash
# Start the FastAPI server
python main.py
```

The API will be available at `http://localhost:8000`

Access the interactive API documentation at: `http://localhost:8000/docs`

#### Option 2: Direct Python Usage

```python
from app.core.module import GrantDiscoveryModule
from app.api.interface import handle_grant_discovery_workflow

# Initialize the module
gdm = GrantDiscoveryModule(dataset_path="data/sample_programs.csv")

# Run a workflow
applicant_profile = {
    "organization_type": "nonprofit",
    "sector": "healthcare",
    "location": "California",
    "funding_range": [500000, 2000000]
}

result = handle_grant_discovery_workflow(
    workflow="Discovery",
    gdm=gdm,
    applicant_profile=applicant_profile
)

print(result)
```

## Workflows

### 1. Discovery Workflow

**Purpose:** Initial grant discovery based on applicant profile

**Required Parameters:**
- `applicant_profile` (dict): Organization profile

**Example:**

```python
applicant_profile = {
    "organization_type": "nonprofit",
    "sector": "healthcare",
    "location": "California",
    "funding_range": [500000, 2000000]
}

result = handle_grant_discovery_workflow(
    workflow="Discovery",
    gdm=gdm,
    applicant_profile=applicant_profile
)

# Returns: session_id, discovery_results, next_steps
```

**API Endpoint:**

```bash
curl -X POST http://localhost:8000/api/discovery \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_profile": {
      "organization_type": "nonprofit",
      "sector": "healthcare",
      "location": "California",
      "funding_range": [500000, 2000000]
    }
  }'
```

### 2. Deep-Dive Workflow

**Purpose:** Comprehensive analysis of a single program

**Required Parameters:**
- `session_id` (str): Existing session ID
- `program_number` (str): Program to analyze

**Example:**

```python
result = handle_grant_discovery_workflow(
    workflow="DeepDive",
    gdm=gdm,
    session_id="your-session-id",
    program_number="10.001"
)

# Returns: analysis with complexity, competition, strategic fit
```

**API Endpoint:**

```bash
curl -X POST http://localhost:8000/api/deep-dive \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your-session-id",
    "program_number": "10.001"
  }'
```

### 3. Strategy Workflow

**Purpose:** Multi-program application strategy

**Required Parameters:**
- `session_id` (str): Existing session ID
- `program_numbers` (list): Programs to include

**Example:**

```python
result = handle_grant_discovery_workflow(
    workflow="Strategy",
    gdm=gdm,
    session_id="your-session-id",
    program_numbers=["10.001", "10.002", "10.003"]
)

# Returns: integrated strategy, timeline, resource plan
```

### 4. Similar Programs Workflow

**Purpose:** Find programs similar to a base program

**Required Parameters:**
- `session_id` (str): Existing session ID
- `base_program_number` (str): Reference program

**Example:**

```python
result = handle_grant_discovery_workflow(
    workflow="SimilarPrograms",
    gdm=gdm,
    session_id="your-session-id",
    base_program_number="10.001"
)

# Returns: similar programs with classification
```

### 5. Export Workflow

**Purpose:** Generate comprehensive export package

**Required Parameters:**
- `session_id` (str): Existing session ID
- `program_numbers` (list): Programs to export

**Example:**

```python
result = handle_grant_discovery_workflow(
    workflow="Export",
    gdm=gdm,
    session_id="your-session-id",
    program_numbers=["10.001", "10.002", "10.003"]
)

# Returns: complete export package
```

## Complete Workflow Example

```python
from app.core.module import GrantDiscoveryModule
from app.api.interface import handle_grant_discovery_workflow

# Initialize
gdm = GrantDiscoveryModule(dataset_path="data/sample_programs.csv")

# 1. Discovery
discovery = handle_grant_discovery_workflow(
    workflow="Discovery",
    gdm=gdm,
    applicant_profile={
        "organization_type": "nonprofit",
        "sector": "healthcare",
        "location": "California",
        "funding_range": [500000, 2000000]
    }
)

session_id = discovery['session_id']
top_program = discovery['discovery_results'][0]['program_number']

# 2. Deep-Dive
deep_dive = handle_grant_discovery_workflow(
    workflow="DeepDive",
    gdm=gdm,
    session_id=session_id,
    program_number=top_program
)

# 3. Similar Programs
similar = handle_grant_discovery_workflow(
    workflow="SimilarPrograms",
    gdm=gdm,
    session_id=session_id,
    base_program_number=top_program
)

# 4. Strategy
top_3 = [p['program_number'] for p in discovery['discovery_results'][:3]]
strategy = handle_grant_discovery_workflow(
    workflow="Strategy",
    gdm=gdm,
    session_id=session_id,
    program_numbers=top_3
)

# 5. Export
export = handle_grant_discovery_workflow(
    workflow="Export",
    gdm=gdm,
    session_id=session_id,
    program_numbers=top_3
)

print(f"Journey complete! Session: {session_id}")
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_context.py

# Run with verbose output
pytest -v
```

## Running Examples

```bash
# Basic usage examples
python examples/basic_usage.py
```

## API Documentation

When the server is running, visit:
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## Session Management

```python
from app.core.context_manager import (
    list_active_sessions,
    cleanup_expired_sessions,
    get_context
)

# List all active sessions
sessions = list_active_sessions()

# Clean up old sessions (default: 1 hour timeout)
removed = cleanup_expired_sessions(timeout_seconds=3600)

# Get a specific session
context = get_context(session_id)
```

## Error Handling

All workflows return a status field:

```python
result = handle_grant_discovery_workflow(...)

if result['status'] == 'success':
    # Process successful result
    pass
elif result['status'] == 'error':
    # Handle error
    print(result['message'])
```

## Data Format

### Applicant Profile

```python
{
    "organization_type": str,  # e.g., "nonprofit", "for_profit"
    "sector": str,              # e.g., "healthcare", "education"
    "location": str,            # e.g., "California", "New York"
    "funding_range": [int, int] # e.g., [50000, 200000]
}
```

### Discovery Results

```python
{
    "status": "success",
    "session_id": str,
    "discovery_results": [
        {
            "program_number": str,
            "program_title": str,
            "department": str,
            "relevance_score": float,
            "component_scores": dict,
            "funding_range": [int, int]
        }
    ],
    "next_steps": list
}
```

## Customization

### Loading Custom Data

```python
import pandas as pd
from app.core.module import GrantDiscoveryModule

# Load your own dataset
df = pd.read_csv("path/to/your/data.csv")
gdm = GrantDiscoveryModule(dataset=df)
```

### Adjusting Scoring Weights

```python
from app.services import scoring

# Modify weights (must sum to 1.0)
scoring.RELEVANCE_WEIGHTS = {
    "eligibility_match": 0.50,
    "funding_fit": 0.20,
    "objective_alignment": 0.15,
    "geographic_relevance": 0.10,
    "program_activity": 0.05
}
```

## Troubleshooting

### Session Not Found Error

Make sure you're using the correct session_id returned from the Discovery workflow.

### Empty Discovery Results

- Check that your dataset is loaded correctly
- Verify the applicant_profile has valid values
- Review the sector mappings in `app/services/scoring.py`

### Module Import Errors

Ensure you're running from the project root directory:

```bash
cd fed_grants
python -m pytest  # For tests
python main.py    # For server
```

## Production Deployment

### Environment Variables

Create a `.env` file:

```
DATASET_PATH=data/federal_assistance.csv
SESSION_TIMEOUT=3600
LOG_LEVEL=INFO
```

### Replace In-Memory Storage

For production, replace the in-memory context storage with Redis or a database:

```python
# In app/core/context_manager.py
# Replace _active_contexts dictionary with Redis connection
```

### Add Authentication

Implement authentication middleware in `app/api/server.py`

## Support

For issues or questions, refer to the README.md or contact support.

