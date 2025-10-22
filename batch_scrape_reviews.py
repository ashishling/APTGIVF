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
from pathlib import Path
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
import traceback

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

def scroll_reviews_section(driver, max_scrolls=100):
    """Scroll the reviews section to load more reviews"""
    try:
        time.sleep(3)
        
        scrolls = 0
        no_change_count = 0
        last_count = 0
        
        # Find the scrollable reviews container
        scrollable_div = None
        try:
            # Try multiple possible selectors for the reviews container
            possible_selectors = [
                "div.m6QErb.DxyBCb.kA9KIf.dS8AEf",  # Main reviews panel
                "div.m6QErb",  # Shorter version
                "div[role='main']",  # Alternative
            ]
            
            for selector in possible_selectors:
                divs = driver.find_elements(By.CSS_SELECTOR, selector)
                for div in divs:
                    # Check if this div has scroll
                    scroll_height = driver.execute_script("return arguments[0].scrollHeight;", div)
                    client_height = driver.execute_script("return arguments[0].clientHeight;", div)
                    if scroll_height > client_height:
                        scrollable_div = div
                        print(f"  ✓ Found scrollable container: {selector}")
                        break
                if scrollable_div:
                    break
        except Exception as e:
            print(f"  ⚠️  Could not find scrollable div: {e}")
        
        print(f"  📜 Starting scroll (max {max_scrolls} scrolls)...")
        
        while scrolls < max_scrolls:
            # Get current review count
            reviews = driver.find_elements(By.CSS_SELECTOR, "div[data-review-id]")
            current_count = len(reviews)
            
            if current_count == 0:
                print(f"  ⚠️  No reviews found to scroll")
                break
            
            # If count hasn't changed, increment no_change_count
            if current_count == last_count:
                no_change_count += 1
                print(f"  ⊗ No new reviews loaded (attempt {no_change_count}/5) - total: {current_count}")
            else:
                # Count changed! Reset no_change and increment scrolls
                loaded = current_count - last_count
                scrolls += 1
                no_change_count = 0
                print(f"  ✓ Scroll {scrolls}: Loaded {loaded} new reviews (total: {current_count})")
            
            # Stop if no new reviews after 5 attempts
            if no_change_count >= 5:
                print(f"  ✓ Reached end after {scrolls} successful scrolls")
                break
            
            last_count = current_count
            
            # Perform scroll
            if scrollable_div:
                # Scroll the specific container
                driver.execute_script(
                    "arguments[0].scrollTop = arguments[0].scrollHeight;", 
                    scrollable_div
                )
            else:
                # Fallback: scroll to last review element
                if reviews:
                    last_review = reviews[-1]
                    driver.execute_script("arguments[0].scrollIntoView({block: 'end'});", last_review)
                    driver.execute_script("window.scrollBy(0, 300);")
            
            # Wait for new content to load
            time.sleep(3)
                
        print(f"  ✓ Scrolling complete: {scrolls} successful scrolls, {last_count} total reviews")
        return scrolls
            
    except Exception as e:
        print(f"  ✗ Error scrolling: {e}")
        import traceback
        traceback.print_exc()
        return 0

def extract_review_dates(driver):
    """Extract only review DATES from the current page (optimized for speed)"""
    review_dates = []
    
    try:
        # Wait for reviews to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-review-id]"))
        )
        
        # Find all review elements
        review_elements = driver.find_elements(By.CSS_SELECTOR, "div[data-review-id]")
        
        for review_elem in review_elements:
            try:
                # Extract ONLY the date - skip everything else for speed
                date = review_elem.find_element(By.CSS_SELECTOR, "span.rsqaWe").text
                if date:
                    review_dates.append(date)
            except:
                continue
        
    except TimeoutException:
        pass
    except Exception as e:
        pass
    
    return review_dates

def scrape_clinic_dates(clinic_data, output_dir='reviews_data', headless=False):
    """Scrape review dates for a single clinic and find oldest review"""
    clinic_name = clinic_data['Clinic Name']
    place_id = clinic_data['Place ID']
    city = clinic_data['City Search']
    total_ratings = clinic_data['Total Ratings']
    
    # Check if already scraped and has valid data
    output_file = os.path.join(output_dir, f"reviews_{place_id}.json")
    if os.path.exists(output_file):
        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
                # Only skip if we have actual dates (more than 10 to ensure quality)
                if existing_data.get('review_dates') and len(existing_data['review_dates']) >= 10:
                    return {
                        'status': 'skipped',
                        'clinic': clinic_name,
                        'reason': 'already scraped with valid data'
                    }
        except:
            pass  # If file is corrupted, re-scrape
    
    print(f"\n{'='*80}")
    print(f"🏥 Scraping: {clinic_name}")
    print(f"📍 City: {city}")
    print(f"⭐ Total Reviews: {total_ratings}")
    print(f"{'='*80}")
    
    url = f"https://www.google.com/maps/place/?q=place_id:{place_id}"
    driver = None
    
    try:
        driver = setup_driver(headless=headless)
        
        # Load the page
        print(f"  🌐 Loading Google Maps...")
        driver.get(url)
        time.sleep(5)  # Increased wait for page load
        
        # Click on Reviews tab
        try:
            print(f"  🔍 Looking for Reviews button...")
            reviews_button = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label*='Reviews']"))
            )
            reviews_button.click()
            print(f"  ✓ Clicked Reviews tab")
            time.sleep(3)  # Increased wait after click
        except Exception as e:
            raise Exception(f"Could not find/click Reviews tab: {e}")
        
        # Scroll to load reviews
        print(f"  📜 Scrolling to load reviews...")
        scrolls = scroll_reviews_section(driver, max_scrolls=100)
        print(f"  ✓ Completed {scrolls} scrolls")
        
        # Extract only dates
        print(f"  📅 Extracting review dates...")
        review_dates = extract_review_dates(driver)
        print(f"  ✓ Extracted {len(review_dates)} review dates")
        
        # Find oldest review
        oldest_date = None
        oldest_review_text = None
        
        for date_str in review_dates:
            parsed_date = parse_relative_date(date_str)
            if parsed_date:
                if oldest_date is None or parsed_date < oldest_date:
                    oldest_date = parsed_date
                    oldest_review_text = date_str
        
        # Save result
        os.makedirs(output_dir, exist_ok=True)
        
        result = {
            'clinic_name': clinic_name,
            'place_id': place_id,
            'city': city,
            'total_reviews_on_gmaps': total_ratings,
            'total_dates_scraped': len(review_dates),
            'scrolls_performed': scrolls,
            'oldest_review_date': oldest_review_text,
            'estimated_launch_year': oldest_date.year if oldest_date else None,
            'estimated_launch_date': oldest_date.strftime('%Y-%m-%d') if oldest_date else None,
            'scraped_at': datetime.now().isoformat(),
            'review_dates': review_dates
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"  ✅ SUCCESS!")
        if oldest_review_text:
            print(f"  📅 Oldest Review: {oldest_review_text}")
            print(f"  🎂 Estimated Launch: {oldest_date.year}")
        else:
            print(f"  ⚠️  No dates found")
        
        return {
            'status': 'success',
            'clinic': clinic_name,
            'dates_found': len(review_dates),
            'oldest_date': oldest_review_text,
            'launch_year': oldest_date.year if oldest_date else None
        }
        
    except Exception as e:
        error_msg = str(e)
        print(f"  ❌ ERROR: {error_msg}")
        
        # Save error result
        os.makedirs(output_dir, exist_ok=True)
        error_result = {
            'clinic_name': clinic_name,
            'place_id': place_id,
            'city': city,
            'total_reviews_on_gmaps': total_ratings,
            'total_dates_scraped': 0,
            'scrolls_performed': 0,
            'oldest_review_date': None,
            'estimated_launch_year': None,
            'estimated_launch_date': None,
            'scraped_at': datetime.now().isoformat(),
            'error': error_msg,
            'review_dates': []
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(error_result, f, indent=2, ensure_ascii=False)
        
        return {
            'status': 'error',
            'clinic': clinic_name,
            'error': error_msg
        }
        
    finally:
        if driver:
            driver.quit()

def batch_scrape_all_clinics(csv_file='ivf_clinics_list.csv', max_workers=3, output_dir='reviews_data', headless=False):
    """
    Scrape all clinics in parallel
    
    Args:
        csv_file: Path to CSV with clinic data
        max_workers: Number of parallel browser instances (default 3, recommended 3-10)
        output_dir: Directory to save JSON files
        headless: Run browsers in headless mode (NOT RECOMMENDED - may fail to scrape)
    """
    print("="*80)
    print("🚀 BATCH REVIEW SCRAPER - OPTIMIZED FOR SPEED")
    print("="*80)
    print(f"📁 Reading clinics from: {csv_file}")
    print(f"🖥️  Browser mode: {'HEADLESS (may fail!)' if headless else 'VISIBLE (recommended)'}")
    
    # Read CSV
    df = pd.read_csv(csv_file)
    
    # Filter out empty rows and rows without Place ID
    df = df.dropna(subset=['Place ID'])
    total_clinics = len(df)
    
    print(f"🏥 Total clinics to scrape: {total_clinics}")
    print(f"🌐 Workers: {max_workers} {'⚠️ (Only 1 recommended!)' if max_workers > 1 else '✅'}")
    print(f"💾 Output directory: {output_dir}/")
    
    # More realistic time estimate (2-4 min per clinic with 1 worker)
    min_time_hours = (total_clinics * 2) // 60
    max_time_hours = (total_clinics * 4) // 60
    print(f"⏱️  Estimated time: {min_time_hours}-{max_time_hours} hours (~{(min_time_hours + max_time_hours) // 2} hours average)")
    print("="*80)
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Track results
    results = {
        'success': 0,
        'skipped': 0,
        'error': 0,
        'total': total_clinics
    }
    
    start_time = time.time()
    
    # Process in parallel
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_clinic = {
            executor.submit(scrape_clinic_dates, row, output_dir, headless): row['Clinic Name']
            for _, row in df.iterrows()
        }
        
        # Process completed tasks
        for i, future in enumerate(as_completed(future_to_clinic), 1):
            clinic_name = future_to_clinic[future]
            
            try:
                result = future.result()
                status = result['status']
                results[status] += 1
                
                # Progress update
                elapsed = time.time() - start_time
                progress = (i / total_clinics) * 100
                print(f"\n📊 Progress: {i}/{total_clinics} ({progress:.1f}%) | "
                      f"✅ {results['success']} | ⏭️  {results['skipped']} | "
                      f"❌ {results['error']} | ⏱️  {elapsed/60:.1f} min")
                
            except Exception as e:
                results['error'] += 1
                print(f"\n❌ Unexpected error for {clinic_name}: {e}")
                traceback.print_exc()
    
    # Final summary
    elapsed = time.time() - start_time
    print("\n" + "="*80)
    print("🎉 BATCH SCRAPING COMPLETE!")
    print("="*80)
    print(f"✅ Successfully scraped: {results['success']}")
    print(f"⏭️  Skipped (already done): {results['skipped']}")
    print(f"❌ Failed: {results['error']}")
    print(f"📊 Total: {results['total']}")
    print(f"⏱️  Total time: {elapsed/60:.1f} minutes")
    print(f"💾 Results saved in: {output_dir}/")
    print("="*80)
    
    return results

if __name__ == "__main__":
    import sys
    
    # Allow customizing number of parallel workers from command line
    max_workers = 1  # Default: 1 worker (only focused window can scroll properly!)
    if len(sys.argv) > 1:
        try:
            max_workers = int(sys.argv[1])
            if max_workers > 1:
                print(f"⚠️  WARNING: You specified {max_workers} workers")
                print(f"⚠️  Only the FOCUSED browser window can scroll properly!")
                print(f"⚠️  Parallel scraping may fail or be very slow")
                print(f"⚠️  RECOMMENDED: Use 1 worker")
        except:
            print(f"Invalid workers argument, using default: 1")
    
    print("\n" + "="*80)
    print("⚠️  CRITICAL LIMITATION DISCOVERED:")
    print("="*80)
    print("🔍 Browser windows MUST STAY FOCUSED to scroll properly!")
    print("   → When you switch apps, scrolling STOPS")
    print("   → When you return focus, scrolling RESUMES")
    print("   → This means parallel workers DON'T WORK (only 1 window can be focused)")
    print("")
    print("="*80)
    print("⚠️  IMPORTANT NOTES:")
    print("="*80)
    print("- Running with 1 worker (sequential scraping)")
    print("- Browser window will be visible and MUST stay focused")
    print("- DO NOT switch apps or the scraping will pause")
    print("- You CANNOT use your computer during scraping")
    print("- Review dates are extracted (not full reviews) for speed")
    print("- Files are saved after EACH clinic (can resume anytime)")
    print("- Already scraped clinics with ≥10 dates will be skipped")
    print("")
    print("⏰ ESTIMATED TIME:")
    print("- 267 clinics × 2-4 min/clinic = ~10-15 hours total")
    print("- Best approach: Run overnight or when away from computer")
    print("- Can stop (Ctrl+C) and resume later - progress is saved")
    print("")
    print("💡 RECOMMENDATION:")
    print("- Start before bed, let run overnight (8-10 hours)")
    print("- Should complete ~150-200 clinics")
    print("- Resume the next night for remaining clinics")
    print("="*80)
    
    input("\n🚀 Press Enter to start batch scraping...\n")
    
    try:
        results = batch_scrape_all_clinics(max_workers=max_workers, headless=False)
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrupted by user!")
        print("💡 You can resume by running the script again - completed clinics will be skipped.")
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        traceback.print_exc()

