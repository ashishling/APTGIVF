import os
import requests
import json
from dotenv import load_dotenv
import pandas as pd

# Load environment variables
load_dotenv()
GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY')

def get_place_reviews(place_id, place_name):
    """Get reviews and review summary for a specific place"""
    url = "https://maps.googleapis.com/maps/api/place/details/json"
    
    # Request reviews field in addition to basic info
    params = {
        'place_id': place_id,
        'fields': 'name,rating,user_ratings_total,reviews',
        'key': GOOGLE_MAPS_API_KEY
    }
    
    print(f"Fetching reviews for: {place_name}")
    print(f"Place ID: {place_id}")
    print("-" * 80)
    
    response = requests.get(url, params=params)
    data = response.json()
    
    if data['status'] == 'OK':
        result = data['result']
        
        # Basic info
        print(f"\n📍 Clinic: {result.get('name', 'N/A')}")
        print(f"⭐ Rating: {result.get('rating', 'N/A')}")
        print(f"💬 Total Reviews: {result.get('user_ratings_total', 'N/A')}")
        
        # Reviews
        reviews = result.get('reviews', [])
        print(f"\n📝 Retrieved {len(reviews)} reviews (Google typically returns max 5 most relevant)")
        print("=" * 80)
        
        if reviews:
            for i, review in enumerate(reviews, 1):
                print(f"\nReview #{i}:")
                print(f"  Author: {review.get('author_name', 'Anonymous')}")
                print(f"  Rating: {'⭐' * review.get('rating', 0)} ({review.get('rating', 0)}/5)")
                print(f"  Time: {review.get('relative_time_description', 'N/A')}")
                print(f"  Text: {review.get('text', 'No text provided')[:200]}...")
                if 'text' in review and len(review['text']) > 200:
                    print(f"         (truncated - full length: {len(review['text'])} chars)")
                print(f"  Language: {review.get('language', 'N/A')}")
                print(f"  Profile Photo: {review.get('profile_photo_url', 'N/A')}")
                
        else:
            print("\n⚠️ No reviews returned by the API")
            print("Note: Google Places API typically only returns the 5 most relevant reviews")
        
        # Save full response to JSON for inspection
        output_file = f'test_review_{place_id}.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Full response saved to: {output_file}")
        
        return result
    else:
        print(f"\n❌ Error: {data['status']}")
        if 'error_message' in data:
            print(f"Error message: {data['error_message']}")
        return None

def main():
    # Read the CSV to get a place ID
    df = pd.read_csv('ivf_clinics_list.csv')
    
    # Let's test with the first highly-rated clinic with many reviews
    # Sort by rating and total ratings
    df_sorted = df.sort_values(['Rating', 'Total Ratings'], ascending=[False, False])
    
    print("Top 10 clinics by rating and reviews:")
    print("=" * 80)
    for idx, row in df_sorted.head(10).iterrows():
        print(f"{idx+1}. {row['Clinic Name']}")
        print(f"   City: {row['City Search']}")
        print(f"   Rating: {row['Rating']} ⭐ ({row['Total Ratings']} reviews)")
        print(f"   Place ID: {row['Place ID']}")
        print()
    
    # Use the top clinic for testing
    test_clinic = df_sorted.iloc[0]
    print("\n" + "=" * 80)
    print("TESTING WITH TOP CLINIC:")
    print("=" * 80)
    
    get_place_reviews(test_clinic['Place ID'], test_clinic['Clinic Name'])
    
    print("\n" + "=" * 80)
    print("\n📊 SUMMARY:")
    print("- Google Places API returns a maximum of 5 most relevant reviews per place")
    print("- To get all reviews, you would need to use web scraping or other methods")
    print("- Reviews include: author, rating, time, text, language, and profile photo")
    print("- Review summary is not a separate field but derived from all reviews")
    print("\n💡 NEXT STEPS:")
    print("1. Decide if 5 reviews per clinic is sufficient for your analysis")
    print("2. If you need more reviews, consider:")
    print("   - Web scraping Google Maps reviews")
    print("   - Using a third-party review aggregation service")
    print("   - Manual collection for key clinics")

if __name__ == "__main__":
    main()

