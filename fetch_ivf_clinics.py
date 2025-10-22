import os
import requests
import csv
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()
GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY')

# Cities with their coordinates
CITIES = {
    'Hyderabad': {'lat': 17.3850, 'lng': 78.4867},
    'Karimnagar': {'lat': 18.4386, 'lng': 79.1288},
    'Warangal': {'lat': 17.9689, 'lng': 79.5941},
    'Kurnool': {'lat': 15.8281, 'lng': 78.0373},
    'Vijayawada': {'lat': 16.5062, 'lng': 80.6480},
    'Visakhapatnam': {'lat': 17.6868, 'lng': 83.2185},
    'Tirupati': {'lat': 13.6288, 'lng': 79.4192}
}

RADIUS = 50000  # 50 km in meters

def search_ivf_clinics(city_name, location):
    """Search for IVF clinics using Google Places API"""
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"

    all_results = []
    params = {
        'location': f"{location['lat']},{location['lng']}",
        'radius': RADIUS,
        'keyword': 'IVF clinic fertility',
        'key': GOOGLE_MAPS_API_KEY
    }

    while True:
        response = requests.get(url, params=params)
        data = response.json()

        if data['status'] == 'OK':
            all_results.extend(data['results'])

            # Check if there are more results
            if 'next_page_token' in data:
                # Wait before making next request (required by Google API)
                time.sleep(2)
                params = {
                    'pagetoken': data['next_page_token'],
                    'key': GOOGLE_MAPS_API_KEY
                }
            else:
                break
        elif data['status'] == 'ZERO_RESULTS':
            print(f"No results found for {city_name}")
            break
        else:
            print(f"Error for {city_name}: {data['status']}")
            if 'error_message' in data:
                print(f"Error message: {data['error_message']}")
            break

    return all_results

def get_place_details(place_id):
    """Get detailed information about a place"""
    url = "https://maps.googleapis.com/maps/api/place/details/json"
    params = {
        'place_id': place_id,
        'fields': 'name,formatted_address,formatted_phone_number,website,rating,user_ratings_total,opening_hours,geometry',
        'key': GOOGLE_MAPS_API_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    if data['status'] == 'OK':
        return data['result']
    return None

def main():
    all_clinics = []
    seen_place_ids = set()

    print("Starting IVF clinic search...")

    for city_name, location in CITIES.items():
        print(f"\nSearching in {city_name}...")
        results = search_ivf_clinics(city_name, location)

        for place in results:
            place_id = place['place_id']

            # Avoid duplicates across cities
            if place_id in seen_place_ids:
                continue
            seen_place_ids.add(place_id)

            print(f"  Found: {place['name']}")

            # Get detailed information
            details = get_place_details(place_id)
            time.sleep(0.1)  # Small delay to respect API limits

            if details:
                clinic_data = {
                    'City Search': city_name,
                    'Clinic Name': details.get('name', ''),
                    'Address': details.get('formatted_address', ''),
                    'Phone': details.get('formatted_phone_number', ''),
                    'Website': details.get('website', ''),
                    'Rating': details.get('rating', ''),
                    'Total Ratings': details.get('user_ratings_total', ''),
                    'Latitude': details.get('geometry', {}).get('location', {}).get('lat', ''),
                    'Longitude': details.get('geometry', {}).get('location', {}).get('lng', ''),
                    'Year Launched': '',  # Empty field for sales team to fill
                    'Place ID': place_id
                }
                all_clinics.append(clinic_data)

    # Write to CSV
    output_file = 'ivf_clinics_list.csv'
    fieldnames = ['City Search', 'Clinic Name', 'Address', 'Phone', 'Website',
                  'Rating', 'Total Ratings', 'Latitude', 'Longitude', 'Year Launched', 'Place ID']

    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_clinics)

    print(f"\n✓ Found {len(all_clinics)} unique IVF clinics")
    print(f"✓ Results saved to {output_file}")
    print("\nThe 'Year Launched' column is empty for your sales team to fill in.")

if __name__ == "__main__":
    main()
