import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import json
import re
from datetime import datetime, timedelta

def parse_relative_date(date_str):
    """Convert relative date string to approximate datetime"""
    if not date_str:
        return None
    
    date_str = date_str.lower()
    now = datetime.now()
    
    # Handle "a" as "1"
    date_str = date_str.replace('a year', '1 year')
    date_str = date_str.replace('a month', '1 month')
    date_str = date_str.replace('a week', '1 week')
    date_str = date_str.replace('a day', '1 day')
    date_str = date_str.replace('an hour', '1 hour')
    
    # Extract number and unit
    match = re.search(r'(\d+)\s*(year|month|week|day|hour|minute)', date_str)
    if not match:
        return None
    
    num = int(match.group(1))
    unit = match.group(2)
    
    if 'year' in unit:
        return now - timedelta(days=num*365)
    elif 'month' in unit:
        return now - timedelta(days=num*30)
    elif 'week' in unit:
        return now - timedelta(weeks=num)
    elif 'day' in unit:
        return now - timedelta(days=num)
    elif 'hour' in unit:
        return now - timedelta(hours=num)
    elif 'minute' in unit:
        return now - timedelta(minutes=num)
    
    return None

def setup_driver(headless=True):
    """Setup Chrome driver with options"""
    chrome_options = Options()
    if headless:
        chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def scroll_reviews_section(driver, max_scrolls=10):
    """Scroll the reviews section to load more reviews"""
    try:
        # Wait a bit for reviews to fully load
        time.sleep(2)
        
        # Find all review elements to scroll to the last one
        scrolls = 0
        no_change_count = 0
        last_review_count = 0
        
        print(f"  Starting scroll... will scroll up to {max_scrolls} times")
        
        while scrolls < max_scrolls:
            # Get current review count
            reviews = driver.find_elements(By.CSS_SELECTOR, "div[data-review-id]")
            current_count = len(reviews)
            
            if current_count > 0:
                # Scroll to the last review element to trigger loading more
                last_review = reviews[-1]
                driver.execute_script("arguments[0].scrollIntoView(true);", last_review)
                
                # Also try scrolling down a bit more
                driver.execute_script("window.scrollBy(0, 500);")
                
                # Wait for new content
                time.sleep(3)
                
                # Check if we loaded new reviews
                new_reviews = driver.find_elements(By.CSS_SELECTOR, "div[data-review-id]")
                new_count = len(new_reviews)
                
                if new_count > current_count:
                    loaded = new_count - current_count
                    scrolls += 1
                    no_change_count = 0
                    print(f"  ✓ Scroll {scrolls}: Loaded {loaded} new reviews (total: {new_count})")
                else:
                    no_change_count += 1
                    print(f"  ⊗ Scroll attempt {scrolls + 1}: No new reviews ({new_count} total) - attempt {no_change_count}/5")
                    
                    # Try harder - scroll in the reviews panel specifically
                    try:
                        # Find the reviews scrollable div by class
                        review_divs = driver.find_elements(By.CSS_SELECTOR, "div.m6QErb")
                        for div in review_divs:
                            # Check if it has overflow
                            overflow = driver.execute_script(
                                "return window.getComputedStyle(arguments[0]).overflowY;", div
                            )
                            if overflow in ['scroll', 'auto']:
                                driver.execute_script(
                                    "arguments[0].scrollTop = arguments[0].scrollHeight;", div
                                )
                                print(f"    Scrolled in overflow div")
                                time.sleep(2)
                                break
                    except:
                        pass
                    
                    # If no change after 5 consecutive attempts, we're done
                    if no_change_count >= 5:
                        print(f"  ✓ Reached end of reviews after {scrolls} successful scrolls")
                        print(f"  ✓ Total reviews loaded: {new_count}")
                        break
            else:
                print("  No reviews found to scroll")
                break
                
        return scrolls
            
    except Exception as e:
        print(f"  ✗ Error scrolling: {e}")
        import traceback
        traceback.print_exc()
        return 0

def extract_reviews(driver):
    """Extract all reviews from the current page"""
    reviews = []
    
    try:
        # Wait for reviews to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-review-id]"))
        )
        
        # Find all review elements
        review_elements = driver.find_elements(By.CSS_SELECTOR, "div[data-review-id]")
        print(f"  Found {len(review_elements)} review elements")
        
        for idx, review_elem in enumerate(review_elements):
            try:
                # Extract author name
                try:
                    author = review_elem.find_element(By.CSS_SELECTOR, "button[aria-label*='Photo']").get_attribute("aria-label")
                    author = author.replace("Photo from ", "").strip()
                except:
                    try:
                        author = review_elem.find_element(By.CSS_SELECTOR, "div.d4r55").text
                    except:
                        author = "Anonymous"
                
                # Extract rating
                try:
                    rating_elem = review_elem.find_element(By.CSS_SELECTOR, "span[role='img'][aria-label*='star']")
                    rating_text = rating_elem.get_attribute("aria-label")
                    rating = float(rating_text.split()[0])
                except:
                    rating = None
                
                # Extract review text - try to click "More" button first
                try:
                    more_button = review_elem.find_element(By.CSS_SELECTOR, "button.w8nwRe")
                    driver.execute_script("arguments[0].click();", more_button)
                    time.sleep(0.3)
                except:
                    pass
                
                try:
                    review_text = review_elem.find_element(By.CSS_SELECTOR, "span.wiI7pd").text
                except:
                    review_text = ""
                
                # Extract date
                try:
                    date = review_elem.find_element(By.CSS_SELECTOR, "span.rsqaWe").text
                except:
                    date = ""
                
                # Extract likes count
                try:
                    likes = review_elem.find_element(By.CSS_SELECTOR, "button[aria-label*='Helpful']").get_attribute("aria-label")
                    likes = likes.split()[0] if likes else "0"
                except:
                    likes = "0"
                
                review_data = {
                    'author': author,
                    'rating': rating,
                    'text': review_text,
                    'date': date,
                    'likes': likes
                }
                
                reviews.append(review_data)
                
            except Exception as e:
                print(f"  Error extracting review {idx+1}: {e}")
                continue
        
    except TimeoutException:
        print("  Timeout waiting for reviews to load")
    except Exception as e:
        print(f"  Error finding reviews: {e}")
    
    return reviews

def scrape_place_reviews(place_id, clinic_name, max_scrolls=10):
    """Scrape all reviews for a given place ID"""
    print(f"\n{'='*80}")
    print(f"Scraping reviews for: {clinic_name}")
    print(f"Place ID: {place_id}")
    print(f"{'='*80}")
    
    # Construct Google Maps URL
    url = f"https://www.google.com/maps/place/?q=place_id:{place_id}"
    
    driver = setup_driver(headless=False)  # Set to True to run in background
    
    try:
        # Load the page
        print("Loading Google Maps...")
        driver.get(url)
        time.sleep(3)
        
        # Try to click on Reviews tab
        try:
            print("Looking for Reviews tab...")
            reviews_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label*='Reviews']"))
            )
            reviews_button.click()
            print("Clicked on Reviews tab")
            time.sleep(2)
        except Exception as e:
            print(f"Could not find/click Reviews tab: {e}")
        
        # Note: Google Maps doesn't have an "oldest" sort option
        # We'll collect all reviews and find the oldest one programmatically
        print("Note: Google Maps doesn't offer 'sort by oldest' option")
        print("Strategy: Scroll extensively to collect all reviews, then find oldest in code")
        
        # Scroll to load more reviews
        print(f"Scrolling to load reviews (max {max_scrolls} scrolls)...")
        scroll_reviews_section(driver, max_scrolls)
        
        # Extract all reviews
        print("Extracting reviews...")
        reviews = extract_reviews(driver)
        
        print(f"\n✓ Successfully scraped {len(reviews)} reviews!")
        
        return reviews
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return []
        
    finally:
        driver.quit()
        print("Browser closed")

def test_single_clinic():
    """Test the scraper with one clinic"""
    # Read the CSV
    df = pd.read_csv('ivf_clinics_list.csv')
    
    # Get a high-review clinic for testing
    df_sorted = df.sort_values(['Rating', 'Total Ratings'], ascending=[False, False])
    test_clinic = df_sorted.iloc[0]
    
    print("Test Clinic Details:")
    print(f"  Name: {test_clinic['Clinic Name']}")
    print(f"  City: {test_clinic['City Search']}")
    print(f"  Rating: {test_clinic['Rating']} ⭐")
    print(f"  Total Reviews: {test_clinic['Total Ratings']}")
    print(f"  Place ID: {test_clinic['Place ID']}")
    
    # Scrape reviews (increase scrolls significantly to reach old reviews)
    reviews = scrape_place_reviews(
        test_clinic['Place ID'], 
        test_clinic['Clinic Name'],
        max_scrolls=100  # Scroll A LOT to reach reviews from years ago (for 2600+ reviews)
    )
    
    if reviews:
        # Find oldest review date
        oldest_date = None
        oldest_review_text = None
        for review in reviews:
            if review['date']:
                parsed_date = parse_relative_date(review['date'])
                if parsed_date:
                    if oldest_date is None or parsed_date < oldest_date:
                        oldest_date = parsed_date
                        oldest_review_text = review['date']
        
        # Save to JSON
        output_file = f"reviews_{test_clinic['Place ID']}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                'clinic_name': test_clinic['Clinic Name'],
                'place_id': test_clinic['Place ID'],
                'total_scraped': len(reviews),
                'oldest_review_date': oldest_review_text,
                'estimated_launch_year': oldest_date.year if oldest_date else None,
                'estimated_launch_date': oldest_date.strftime('%Y-%m-%d') if oldest_date else None,
                'reviews': reviews
            }, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Reviews saved to: {output_file}")
        
        # Display sample reviews
        print("\n" + "="*80)
        print("SAMPLE REVIEWS:")
        print("="*80)
        for i, review in enumerate(reviews[:3], 1):
            print(f"\nReview #{i}:")
            print(f"  Author: {review['author']}")
            print(f"  Rating: {review['rating']} ⭐")
            print(f"  Date: {review['date']}")
            print(f"  Text: {review['text'][:150]}..." if len(review['text']) > 150 else f"  Text: {review['text']}")
            print(f"  Likes: {review['likes']}")
        
        # Statistics
        print("\n" + "="*80)
        print("STATISTICS:")
        print("="*80)
        print(f"Total reviews scraped: {len(reviews)}")
        
        ratings_count = [r['rating'] for r in reviews if r['rating']]
        if ratings_count:
            avg_rating = sum(ratings_count) / len(ratings_count)
            print(f"Average rating: {avg_rating:.2f} ⭐")
            
            from collections import Counter
            rating_dist = Counter(ratings_count)
            print("\nRating distribution:")
            for rating in sorted(rating_dist.keys(), reverse=True):
                print(f"  {int(rating)} ⭐: {rating_dist[rating]} reviews")
        
        # Find oldest review by parsing all dates
        print("\n" + "="*80)
        print("🕰️  OLDEST REVIEW (Clinic Launch Indicator):")
        print("="*80)
        
        oldest_review = None
        oldest_date = None
        
        for review in reviews:
            if review['date']:
                parsed_date = parse_relative_date(review['date'])
                if parsed_date:
                    if oldest_date is None or parsed_date < oldest_date:
                        oldest_date = parsed_date
                        oldest_review = review
        
        if oldest_review:
            print(f"Date: {oldest_review['date']}")
            print(f"Approximate Date: {oldest_date.strftime('%B %Y')}")
            print(f"Estimated Year Launched: {oldest_date.year}")
            print(f"Author: {oldest_review['author']}")
            print(f"Rating: {oldest_review['rating']} ⭐")
            print(f"Text: {oldest_review['text'][:200]}..." if len(oldest_review['text']) > 200 else f"Text: {oldest_review['text']}")
            print(f"\n💡 This suggests the clinic was operational by approximately {oldest_date.strftime('%B %Y')}")
            print(f"   **Year Launched: {oldest_date.year}**")
        else:
            print("Could not determine oldest review date")
    
    return reviews

if __name__ == "__main__":
    print("="*80)
    print("GOOGLE MAPS REVIEWS SCRAPER")
    print("="*80)
    print("\n⚠️  IMPORTANT NOTES:")
    print("- This will open a Chrome browser window")
    print("- The scraper respects rate limits with delays")
    print("- Google Maps doesn't have 'sort by oldest' option")
    print("- We'll scroll AGGRESSIVELY (up to 100 scrolls) to load old reviews")
    print("- For clinics with 2,600+ reviews, this will take several minutes")
    print("- The code will parse dates and find the oldest review")
    print("- The oldest review date = approximate clinic launch year")
    print("\n⏰ ESTIMATED TIME: 5-10 minutes per clinic with 2000+ reviews")
    print("\n")
    
    input("Press Enter to start scraping...")
    
    reviews = test_single_clinic()
    
    print("\n" + "="*80)
    print("NEXT STEPS:")
    print("="*80)
    print("1. Review the scraped data in the JSON file")
    print("2. Check the oldest review date - this indicates clinic launch")
    print("3. If satisfied, modify script to scrape all clinics")
    print("4. Consider adding delays between clinics to avoid rate limiting")
    print("5. You can run this in headless mode by changing headless=True")
    print("\n💡 TIP: The 'Year Launched' field in your CSV can be populated with")
    print("   the year from the oldest review date!")

