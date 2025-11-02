Grant Discovery System - Usage Examples

Simple Discovery Example
============================================================
Found 10 matching programs

Top match:
- Agricultural Innovation Fund
- Department: Department of Agriculture
- Score: 0.738
- Funding: $75,000 - $400,000



============================================================
STEP 1: Grant Discovery
============================================================
Session ID: 46a2016e-5528-43ab-bcfc-b1eb8a984513
Programs found: 10

Top 3 matches:
1. Community Health Centers (Score: 0.886)
2. Rural Healthcare Access (Score: 0.742)
3. Affordable Housing Development (Score: 0.657)

============================================================
STEP 2: Deep-Dive Analysis
============================================================
Program: Community Health Centers
Complexity: moderate
Estimated hours: 40
Competition: Moderate competition - Good chances with strong application

============================================================
STEP 3: Similar Programs
============================================================
Similar programs found: 1
- Rural Healthcare Access (Classification: high_synergy)

============================================================
STEP 4: Application Strategy
============================================================
Strategy developed for 3 programs
Total duration: 6 weeks
Total hours: 100

============================================================
STEP 5: Export Package
============================================================
(fed_grants) PS C:\Users\sidki\source\repos\fed_grants> & c:/Users/sidki/source/repos/fed_grants/.venv/Scripts/python.exe c:/Users/sidki/source/repos/fed_grants/examples/use_sam_data.py
======================================================================
Grant Discovery System - Using Real SAM.gov Data
======================================================================

📊 Loading SAM.gov data...
Loading SAM.gov data from: data/AssistanceListings_GrantsGov_PUBLIC_DAILY_20251001.csv
✓ Loaded with utf-8 encoding
✓ Loaded 2565 programs
✓ Adapted to internal format
✓ Ready to search 2565 federal programs

======================================================================
Example 1: Healthcare Nonprofit in California
======================================================================

✓ Session ID: 5cba815a-4060-4d46-9821-6a48f35a1110
✓ Found 10 matching programs

Top 5 matches:

1. Affordable Care Act Program for Early Detection of Certain Medical Conditions Related to Environmental Health Hazards
   Program #: 93.534
   Agency: CENTERS FOR DISEASE CONTROL AND PREVENTION, HEALTH AND HUMAN SERVICES, DEPARTMENT OF
   Relevance Score: 0.449

2. Delta Health Care Services Grant Program
   Program #: 10.874
   Agency: RURAL BUSINESS COOPERATIVE SERVICE, AGRICULTURE, DEPARTMENT OF
   Relevance Score: 0.406

3. Law Enforcement Mental Health and Wellness Act
   Program #: 16.07
   Agency: COMMUNITY ORIENTED POLICING SERVICE, JUSTICE, DEPARTMENT OF
   Relevance Score: 0.406

4. UNIVERSAL SERVICE FUND - RURAL HEALTH CARE
   Program #: 32.005
   Agency: FEDERAL COMMUNICATIONS COMMISSION, FEDERAL COMMUNICATIONS COMMISSION
   Relevance Score: 0.406

5. Veterans State Adult Day Health Care
   Program #: 64.026
   Agency: VA HEALTH ADMINISTRATION CENTER, VETERANS AFFAIRS, DEPARTMENT OF
   Relevance Score: 0.406

======================================================================
Analyzing Top Program...
======================================================================

✓ Program: Affordable Care Act Program for Early Detection of Certain Medical Conditions Related to Environmental Health Hazards
✓ URL: https://sam.gov/fal/3b69c6b86a6e4d61987d0f178556a005/view
✓ Complexity: simple
✓ Estimated Hours: 20


======================================================================
Example 2: Educational Institution
======================================================================

✓ Found 10 education-related programs

Top 3 matches:
1. Academic Exchange Programs - Educational Advising and Student Services
   Score: 0.729
2. Improving Student Health and Academic Achievement through Nutrition, Physical Activity and the Management of Chronic Conditions in Schools
   Score: 0.729
3. State Agency: Farm to School Program Training and Curricula
   Score: 0.686


======================================================================
Summary
======================================================================
✓ Successfully searched 2565 federal assistance programs
✓ System is working with real SAM.gov data

💡 Tip: Visit the program URLs for complete details:
   - Detailed eligibility requirements
   - Current funding amounts
   - Application deadlines
   - Full program descriptions

📚 Note: This adapter uses heuristics for basic matching.
   For production use, consider fetching full details via API.
(fed_grants) PS C:\Users\sidki\source\repos\fed_grants> & c:/Users/sidki/source/repos/fed_grants/.venv/Scripts/python.exe c:/Users/sidki/source/repos/fed_grants/explore_sam_data.py

============================================================
Trying encoding: utf-8
============================================================
✓ Success with utf-8!

Dataset shape: (3, 6)
Total columns: 6

All columns:
   1. Program Title
   2. Program Number
   3. Agency
   4. Published Date
   5. Parent Shortname
   6. URL

============================================================
First record sample:
============================================================
Program Title                           : Agricultural Research Basic and Applied Research
Program Number                          : 10.001
Agency                                  : AGRICULTURAL RESEARCH SERVICE, AGRICULTURE, DEPARTMENT OF
Published Date                          : Jan 01,1965
Parent Shortname                        : USDA
URL                                     : https://sam.gov/fal/d8d161028bcd44518cf0403bb88cd50c/view