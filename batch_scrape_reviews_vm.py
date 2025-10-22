"""
VM-Optimized batch scraper for Google Cloud/AWS/DigitalOcean
Includes additional Chrome flags and delays for remote desktop environments
"""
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

def setup_driver_vm():
    """Setup Chrome driver with VM/remote desktop optimized options"""
    chrome_options = Options()
    
    # NEVER use headless on VM - defeats the purpose!
    # chrome_options.add_argument('--headless')  # DISABLED
    
    # Standard flags
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    
    # VM-specific optimizations
    chrome_options.add_argument('--disable-gpu')  # Reduce GPU dependency on VMs
    chrome_options.add_argument('--window-size=1920,1080')  # Explicit window size
    chrome_options.add_argument('--start-maximized')  # Start maximized for better focus
    chrome_options.add_argument('--disable-extensions')  # Reduce overhead
    chrome_options.add_argument('--disable-infobars')  # Remove notification bars
    chrome_options.add_argument('--disable-notifications')  # No notification popups
    
    # Force enable JavaScript (ensure it's not throttled)
    chrome_options.add_argument('--disable-features=ThrottleDisplayNoneAndVisibilityHiddenCrossOriginIframes')
    
    # User agent
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # Disable automation flags
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Set page load timeout
    driver.set_page_load_timeout(30)
    
    # Execute CDP command to prevent detection
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': '''
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        '''
    })
    
    return driver

def scroll_reviews_section_vm(driver, max_scrolls=100):
    """VM-optimized scroll with more aggressive approach and longer waits"""
    try:
        time.sleep(5)  # Longer initial wait for VM rendering
        
        scrolls = 0
        no_change_count = 0
        last_count = 0
        
        # Find the scrollable reviews container
        scrollable_div = None
        try:
            possible_selectors = [
                "div.m6QErb.DxyBCb.kA9KIf.dS8AEf",
                "div.m6QErb",
                "div[role='main']",
            ]
            
            for selector in possible_selectors:
                divs = driver.find_elements(By.CSS_SELECTOR, selector)
                for div in divs:
                    scroll_height = driver.execute_script("return arguments[0].scrollHeight;", div)
                    client_height = driver.execute_script("return arguments[0].clientHeight;", div)
                    if scroll_height > client_height:
                        scrollable_div = div
                        print(f"  ✓ Found scrollable container: {selector}")
                        # Focus the element explicitly
                        driver.execute_script("arguments[0].focus();", div)
                        time.sleep(1)
                        break
                if scrollable_div:
                    break
        except Exception as e:
            print(f"  ⚠️  Could not find scrollable div: {e}")
        
        print(f"  📜 Starting scroll (max {max_scrolls} scrolls)...")
        print(f"  ⏰ VM Mode: Using longer waits (4 seconds per scroll)")
        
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
                print(f"  ⊗ No new reviews loaded (attempt {no_change_count}/7) - total: {current_count}")
            else:
                # Count changed! Reset no_change and increment scrolls
                loaded = current_count - last_count
                scrolls += 1
                no_change_count = 0
                print(f"  ✓ Scroll {scrolls}: Loaded {loaded} new reviews (total: {current_count})")
            
            # Stop if no new reviews after 7 attempts (increased for VM)
            if no_change_count >= 7:
                print(f"  ✓ Reached end after {scrolls} successful scrolls")
                break
            
            last_count = current_count
            
            # Perform scroll - multiple methods for VM reliability
            if scrollable_div:
                # Method 1: Scroll the container
                driver.execute_script(
                    "arguments[0].scrollTop = arguments[0].scrollHeight;", 
                    scrollable_div
                )
                time.sleep(2)
                
                # Method 2: Also try scrolling to last element
                if reviews:
                    last_review = reviews[-1]
                    driver.execute_script(
                        "arguments[0].scrollIntoView({behavior: 'smooth', block: 'end'});", 
                        last_review
                    )
                time.sleep(2)
                
            else:
                # Fallback: multiple scroll methods
                if reviews:
                    last_review = reviews[-1]
                    # Try multiple scroll techniques
                    driver.execute_script("arguments[0].scrollIntoView({block: 'end'});", last_review)
                    time.sleep(1)
                    driver.execute_script("window.scrollBy(0, 500);")
                    time.sleep(1)
            
            # Extra wait for VM/remote desktop to catch up
            time.sleep(4)  # Longer wait for remote desktop rendering
                
        print(f"  ✓ Scrolling complete: {scrolls} successful scrolls, {last_count} total reviews")
        return scrolls
            
    except Exception as e:
        print(f"  ✗ Error scrolling: {e}")
        import traceback
        traceback.print_exc()
        return 0

def extract_review_dates(driver):
    """Extract only review DATES from the current page"""
    review_dates = []
    
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-review-id]"))
        )
        
        review_elements = driver.find_elements(By.CSS_SELECTOR, "div[data-review-id]")
        
        for review_elem in review_elements:
            try:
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

def scrape_clinic_dates(clinic_data, output_dir='reviews_data'):
    """Scrape review dates for a single clinic - VM optimized"""
    clinic_name = clinic_data['Clinic Name']
    place_id = clinic_data['Place ID']
    city = clinic_data['City Search']
    total_ratings = clinic_data['Total Ratings']
    
    # Check if already scraped
    output_file = os.path.join(output_dir, f"reviews_{place_id}.json")
    if os.path.exists(output_file):
        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
                if existing_data.get('review_dates') and len(existing_data['review_dates']) >= 10:
                    return {
                        'status': 'skipped',
                        'clinic': clinic_name,
                        'reason': 'already scraped with valid data'
                    }
        except:
            pass
    
    print(f"\n{'='*80}")
    print(f"🏥 Scraping: {clinic_name}")
    print(f"📍 City: {city}")
    print(f"⭐ Total Reviews: {total_ratings}")
    print(f"{'='*80}")
    
    url = f"https://www.google.com/maps/place/?q=place_id:{place_id}"
    driver = None
    
    try:
        driver = setup_driver_vm()
        
        print(f"  🌐 Loading Google Maps...")
        driver.get(url)
        time.sleep(7)  # Longer wait for VM
        
        # Click on Reviews tab
        try:
            print(f"  🔍 Looking for Reviews button...")
            reviews_button = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label*='Reviews']"))
            )
            # Scroll button into view first
            driver.execute_script("arguments[0].scrollIntoView(true);", reviews_button)
            time.sleep(1)
            reviews_button.click()
            print(f"  ✓ Clicked Reviews tab")
            time.sleep(5)  # Longer wait after click for VM
        except Exception as e:
            raise Exception(f"Could not find/click Reviews tab: {e}")
        
        # Scroll to load reviews
        print(f"  📜 Scrolling to load reviews (VM mode - slower but more reliable)...")
        scrolls = scroll_reviews_section_vm(driver, max_scrolls=100)
        print(f"  ✓ Completed {scrolls} scrolls")
        
        # Extract dates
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
            'review_dates': review_dates,
            'vm_mode': True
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
            'review_dates': [],
            'vm_mode': True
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

def batch_scrape_all_clinics(csv_file='ivf_clinics_list.csv', output_dir='reviews_data'):
    """Scrape all clinics sequentially (VM mode - always 1 worker)"""
    print("="*80)
    print("🚀 VM-OPTIMIZED BATCH REVIEW SCRAPER")
    print("="*80)
    print(f"📁 Reading clinics from: {csv_file}")
    print(f"🖥️  Mode: VM-OPTIMIZED (remote desktop friendly)")
    print(f"⏰ Using longer waits and multiple scroll methods")
    
    df = pd.read_csv(csv_file)
    df = df.dropna(subset=['Place ID'])
    total_clinics = len(df)
    
    print(f"🏥 Total clinics to scrape: {total_clinics}")
    print(f"🌐 Workers: 1 (sequential)")
    print(f"💾 Output directory: {output_dir}/")
    
    min_time_hours = (total_clinics * 3) // 60  # 3-5 min per clinic with VM waits
    max_time_hours = (total_clinics * 5) // 60
    print(f"⏱️  Estimated time: {min_time_hours}-{max_time_hours} hours")
    print(f"    (VM mode is slower but more reliable)")
    print("="*80)
    
    os.makedirs(output_dir, exist_ok=True)
    
    results = {
        'success': 0,
        'skipped': 0,
        'error': 0,
        'total': total_clinics
    }
    
    start_time = time.time()
    
    # Process sequentially (no parallel on VM)
    for i, (_, clinic_data) in enumerate(df.iterrows(), 1):
        try:
            result = scrape_clinic_dates(clinic_data, output_dir)
            status = result['status']
            results[status] += 1
            
            elapsed = time.time() - start_time
            progress = (i / total_clinics) * 100
            print(f"\n📊 Progress: {i}/{total_clinics} ({progress:.1f}%) | "
                  f"✅ {results['success']} | ⏭️  {results['skipped']} | "
                  f"❌ {results['error']} | ⏱️  {elapsed/60:.1f} min")
            
        except Exception as e:
            results['error'] += 1
            print(f"\n❌ Unexpected error for {clinic_data['Clinic Name']}: {e}")
            traceback.print_exc()
    
    elapsed = time.time() - start_time
    print("\n" + "="*80)
    print("🎉 BATCH SCRAPING COMPLETE!")
    print("="*80)
    print(f"✅ Successfully scraped: {results['success']}")
    print(f"⏭️  Skipped (already done): {results['skipped']}")
    print(f"❌ Failed: {results['error']}")
    print(f"📊 Total: {results['total']}")
    print(f"⏱️  Total time: {elapsed/60:.1f} minutes ({elapsed/3600:.1f} hours)")
    print(f"💾 Results saved in: {output_dir}/")
    print("="*80)
    
    return results

if __name__ == "__main__":
    print("\n" + "="*80)
    print("🌐 VM-OPTIMIZED SCRAPER FOR GOOGLE CLOUD / AWS / DIGITALOCEAN")
    print("="*80)
    print("This version is specifically optimized for remote desktop environments.")
    print("")
    print("✨ VM OPTIMIZATIONS:")
    print("  • Longer wait times (4-7 seconds vs 2-3 seconds)")
    print("  • Multiple scroll methods for reliability")
    print("  • Explicit focus on scroll containers")
    print("  • Chrome flags optimized for VMs")
    print("  • More retry attempts (7 vs 5)")
    print("  • Sequential processing only (1 worker)")
    print("")
    print("⚠️  REQUIREMENTS:")
    print("  • Must be running in Chrome Remote Desktop or VNC")
    print("  • Browser window must be visible and in focus")
    print("  • Do NOT minimize the remote desktop window")
    print("")
    print("⏰ ESTIMATED TIME:")
    print("  • ~3-5 minutes per clinic (slower than local)")
    print("  • 267 clinics = 13-22 hours total")
    print("  • Can stop (Ctrl+C) and resume later")
    print("="*80)
    
    input("\n🚀 Press Enter to start VM-optimized scraping...\n")
    
    try:
        results = batch_scrape_all_clinics()
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrupted by user!")
        print("💡 Resume by running the script again - completed clinics are skipped.")
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        traceback.print_exc()

