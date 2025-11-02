# Using Real SAM.gov Data

## 🎯 You're Now Connected to Real Federal Programs!

Your Grant Discovery System is now working with **2,565 real federal assistance programs** from SAM.gov (as of October 1, 2025).

## ✅ What's Working

### 1. Data Adapter
- ✅ Automatically handles SAM.gov CSV format
- ✅ Converts 6-column SAM format to rich internal format
- ✅ Smart encoding detection (handles Windows-1252/Latin-1)
- ✅ Infers eligibility from program titles
- ✅ Preserves original SAM.gov URLs for detailed info

### 2. Real Data Discovery
```bash
# Search 2,565 real federal programs
uv run python examples/use_sam_data.py
```

## 📊 SAM.gov Data Structure

**Original SAM.gov Columns:**
- Program Title
- Program Number
- Agency
- Published Date
- Parent Shortname
- URL

**Adapted Format** (what our system uses):
- All original columns +
- Inferred eligibility
- Default application process
- Location focus
- Activity status
- Plus fields needed for scoring

## 🚀 Quick Start with Real Data

### Option 1: Use the Example Script

```bash
uv run python examples/use_sam_data.py
```

This searches all 2,565 programs with different profiles:
- Healthcare nonprofit in California
- Educational institution in New York

### Option 2: Use in Your Own Code

```python
from app.core.module import GrantDiscoveryModule
from app.services.data_adapter import load_sam_data
from app.api.interface import handle_grant_discovery_workflow

# Load real SAM.gov data
df = load_sam_data('data/AssistanceListings_GrantsGov_PUBLIC_DAILY_20251001.csv')
print(f"Loaded {len(df)} real programs!")

# Create module
gdm = GrantDiscoveryModule(dataset=df)

# Search with your profile
result = handle_grant_discovery_workflow(
    workflow="Discovery",
    gdm=gdm,
    applicant_profile={
        "organization_type": "nonprofit",
        "sector": "healthcare",
        "location": "California",
        "funding_range": [100000, 1000000]
    }
)

# Get results
for program in result['discovery_results'][:5]:
    print(f"{program['program_title']}")
    print(f"  Score: {program['relevance_score']}")
    print(f"  URL: Visit SAM.gov for details")
```

## 🔍 Data Limitations & Solutions

### Current Limitations

Since SAM.gov exports only have basic info:
- ❌ No detailed descriptions
- ❌ No funding amounts
- ❌ No deadline information
- ❌ No detailed eligibility criteria

### Solutions

**For each matched program, the system provides the SAM.gov URL where you can find:**
- ✅ Complete program descriptions
- ✅ Exact eligibility requirements
- ✅ Current funding amounts
- ✅ Application deadlines
- ✅ Contact information

**Example:**
```python
# After discovery, get the URL
program_url = adapted_df[adapted_df['program_number'] == '93.534']['program_url'].iloc[0]
print(f"Full details: {program_url}")
# Output: https://sam.gov/fal/3b69c6b86a6e4d61987d0f178556a005/view
```

## 💡 Intelligent Matching

Even with basic data, the system intelligently infers eligibility:

```python
# Heuristic patterns:
"research" in title → Universities, research institutions
"education" in title → Educational institutions
"rural" in title → Rural communities, farmers
"health" in title → Healthcare providers
"community" in title → State/local governments
```

## 🎨 Advanced: Enhance with API Data

For production use, you can enhance the SAM.gov data:

```python
from app.services.data_adapter import SAMDataAdapter
import requests

class EnhancedSAMAdapter(SAMDataAdapter):
    def fetch_details(self, program_url):
        """Fetch full details from SAM.gov API"""
        # Implement API call to get:
        # - Full description
        # - Funding amounts
        # - Deadlines
        # - Detailed eligibility
        pass
```

## 📈 Performance with Real Data

With 2,565 programs:
- **Discovery**: ~1-2 seconds
- **Deep-Dive**: Instant (with caching)
- **Strategy**: ~2-3 seconds
- **Similar Programs**: ~1 second

## 🔄 Updating SAM.gov Data

To get the latest data:

1. **Visit**: https://sam.gov/content/assistance-listings
2. **Download**: Latest CSV export
3. **Replace**: `data/AssistanceListings_GrantsGov_PUBLIC_DAILY_YYYYMMDD.csv`
4. **Update** examples to use new filename

Or keep both:
```python
# Use sample data for testing
gdm_sample = GrantDiscoveryModule(dataset_path="data/sample_programs.csv")

# Use real data for production
sam_df = load_sam_data('data/AssistanceListings_GrantsGov_PUBLIC_DAILY_20251001.csv')
gdm_real = GrantDiscoveryModule(dataset=sam_df)
```

## 📊 Example Search Results

### Healthcare Nonprofit Search
```
Found: 10 matching programs
Top Match: Affordable Care Act Program for Early Detection
Score: 0.449
Agency: CDC
URL: https://sam.gov/fal/3b69c6b86a6e4d61987d0f178556a005/view
```

### Education Institution Search
```
Found: 10 matching programs
Top Match: Academic Exchange Programs
Score: 0.729
Agency: State Department
```

## 🛠️ Troubleshooting

### Issue: File encoding error
**Solution**: The adapter now auto-detects encoding ✅

### Issue: Want more detailed data
**Solution**: Visit the SAM.gov URLs provided in results

### Issue: Relevance scores seem low
**Explanation**: Limited data means conservative matching. Visit URLs to verify fit.

## 🎯 Best Practices

1. **Use SAM URLs**: Always direct users to visit the SAM.gov URL for complete details
2. **Verify Eligibility**: Heuristic matches are estimates - verify on SAM.gov
3. **Check Deadlines**: Deadline info must come from SAM.gov
4. **Funding Amounts**: Not available in export - check SAM.gov
5. **Stay Updated**: Download fresh SAM.gov data regularly

## 📚 Additional Resources

- **SAM.gov**: https://sam.gov/content/assistance-listings
- **API Documentation**: https://open.gsa.gov/api/entity-api/
- **Example Script**: `examples/use_sam_data.py`
- **Data Adapter**: `app/services/data_adapter.py`

## 🚀 Next Steps

1. ✅ System works with 2,565 real programs
2. 💡 Consider fetching details via SAM.gov API
3. 🔄 Set up regular data updates
4. 📈 Add analytics on search patterns
5. 🎨 Build web interface for end users

---

**You now have a fully functional grant discovery system working with real federal data!** 🎉

Run: `uv run python examples/use_sam_data.py` to see it in action!

