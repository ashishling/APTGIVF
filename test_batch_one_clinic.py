"""
Quick test script to verify batch scraper works for ONE clinic
before running the full batch of 267 clinics
"""
import pandas as pd
from batch_scrape_reviews import scrape_clinic_dates
import json

print("="*80)
print("🧪 TESTING BATCH SCRAPER WITH ONE CLINIC")
print("="*80)

# Read CSV
df = pd.read_csv('ivf_clinics_list.csv')

# Get a clinic that previously failed (0 dates)
# This will verify the fix works
test_clinic = df.iloc[0]  # First clinic

print(f"\n📋 Test Clinic:")
print(f"  Name: {test_clinic['Clinic Name']}")
print(f"  City: {test_clinic['City Search']}")
print(f"  Total Reviews: {test_clinic['Total Ratings']}")
print(f"  Place ID: {test_clinic['Place ID']}")

print("\n⚠️  IMPORTANT:")
print("  - A browser window will open (visible mode)")
print("  - You'll see detailed scroll progress in real-time")
print("  - Watch for 'Scroll X: Loaded Y new reviews' messages")
print("  - This will take 2-5 minutes depending on review count")
print("="*80)

input("\nPress Enter to start test...\n")

# Run scraper
result = scrape_clinic_dates(test_clinic, output_dir='reviews_data', headless=False)

# Show results
print("\n" + "="*80)
print("🎉 TEST COMPLETE!")
print("="*80)
print(f"Status: {result['status']}")

if result['status'] == 'success':
    print(f"✅ Dates found: {result['dates_found']}")
    print(f"📅 Oldest review: {result.get('oldest_date', 'N/A')}")
    print(f"🎂 Launch year: {result.get('launch_year', 'N/A')}")
    
    # Load and display the saved file
    place_id = test_clinic['Place ID']
    with open(f'reviews_data/reviews_{place_id}.json', 'r') as f:
        data = json.load(f)
    
    print("\n📊 Detailed Results:")
    print(f"  Total reviews on Google Maps: {int(test_clinic['Total Ratings'])}")
    print(f"  Dates successfully scraped: {data['total_dates_scraped']}")
    print(f"  Scrolls performed: {data['scrolls_performed']}")
    print(f"  Oldest review: {data['oldest_review_date']}")
    print(f"  Estimated launch year: {data['estimated_launch_year']}")
    
    print("\n📊 Sample of extracted dates:")
    for i, date in enumerate(data['review_dates'][:10], 1):
        print(f"  {i}. {date}")
    
    if data['total_dates_scraped'] > 10:
        print(f"  ... and {data['total_dates_scraped'] - 10} more dates")
    
    # Validation
    print("\n🔍 VALIDATION:")
    if data['scrolls_performed'] == 0:
        print("  ⚠️  WARNING: 0 scrolls performed - only got initial 20 reviews!")
        print("  ❌ TEST FAILED: Scrolling is not working")
        print("  💡 The browser window should show scrolling activity")
    elif data['total_dates_scraped'] <= 25:
        print("  ⚠️  WARNING: Very few reviews scraped - scrolling may not be working well")
        print("  💡 Expected more reviews for a clinic with {:.0f} total ratings".format(test_clinic['Total Ratings']))
    else:
        print(f"  ✅ Scrolling worked! Got {data['scrolls_performed']} successful scrolls")
        print(f"  ✅ Scraped {data['total_dates_scraped']} dates")
        print("\n✅ TEST PASSED! Scraper is working correctly.")
        print("💡 You can now run: python batch_scrape_reviews.py 3")
    
elif result['status'] == 'skipped':
    print(f"⏭️  {result['reason']}")
    print("💡 Clinic already has valid data")
    
else:
    print(f"❌ Error: {result.get('error', 'Unknown')}")
    print("💡 Check the error message above for debugging")

print("="*80)

