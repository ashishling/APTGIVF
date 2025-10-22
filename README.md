# IVF Clinics Finder

This script uses the Google Maps Places API to find IVF clinics within 50 km of major cities in Andhra Pradesh and Telangana.

## Cities Covered
- Hyderabad
- Karimnagar
- Warangal
- Kurnool
- Vijayawada
- Visakhapatnam (Vizag)
- Tirupati

## Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure your `.env` file contains your Google Maps API key:
```
GOOGLE_MAPS_API_KEY=your_api_key_here
```

## Running the Script

```bash
python fetch_ivf_clinics.py
```

## Output

The script generates a CSV file (`ivf_clinics_list.csv`) with the following columns:
- City Search: The city used for the search
- Clinic Name
- Address
- Phone
- Website
- Rating
- Total Ratings
- Latitude
- Longitude
- **Year Launched**: Empty field for your sales team to fill in
- Place ID: Google's unique identifier for the location

## Notes

- The script automatically handles pagination to get all results
- Duplicates are removed (same clinic appearing in multiple city searches)
- There are small delays between API calls to respect Google's rate limits
- The "Year Launched" column is intentionally left blank for manual data entry
