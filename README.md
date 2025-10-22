# 🏥 IVF Clinics in India - Interactive Map & Data Scraper

A comprehensive data visualization and web scraping project for IVF (In Vitro Fertilization) clinics across India. Features an interactive map showing 267+ clinics and automated scraping to determine clinic launch dates from Google Maps reviews.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red.svg)
![Selenium](https://img.shields.io/badge/selenium-4.0+-green.svg)

## 📊 Features

### 1. Interactive Map Visualization
- **267 IVF clinics** across major Indian cities
- Color-coded markers by city
- Review count badges on each pin
- Clickable markers with detailed clinic information
- Filterable by city and rating
- Built with Streamlit + Folium

### 2. Google Maps Review Scraper
- Scrapes review dates from Google Maps
- Finds the **oldest review** to estimate clinic launch date
- Handles dynamic scrolling to load all reviews
- Optimized to extract only dates (not full reviews) for speed
- Saves results incrementally (can resume if interrupted)

### 3. Batch Processing
- Processes all 267 clinics sequentially
- Auto-skips already-scraped clinics
- Detailed progress logging
- Error handling and retry logic

## 🚀 Quick Start

### Prerequisites

```bash
python 3.8+
pip
```

### Installation

```bash
# Clone the repository
git clone https://github.com/ashishling/APTGIVF.git
cd APTGIVF

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run the Map Visualization

```bash
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## 📁 Project Structure

```
APTGIVFClinics/
├── app.py                          # Streamlit web app
├── ivf_clinics_list.csv           # Main dataset (267 clinics)
├── fetch_ivf_clinics.py           # Google Places API data fetcher
├── scrape_reviews.py              # Single clinic scraper
├── batch_scrape_reviews.py        # Batch scraper for all clinics
├── test_batch_one_clinic.py       # Test script for validation
├── requirements.txt               # Python dependencies
├── BROWSER_FOCUS_ISSUE.md         # Important browser focus limitation
├── SCRAPING_FIX.md                # Scrolling fix documentation
├── VM_SETUP_GUIDE.md              # Cloud VM setup guide
└── reviews_data/                  # Scraped review data (JSON files)
```

## 🗺️ Data Coverage

**Cities:** Hyderabad, Karimnagar, Kurnool, Vijayawada, Visakhapatnam, Tirupati

**Metrics per clinic:**
- Name, Address, Phone, Website
- Google Maps Rating (1-5 stars)
- Total Reviews Count
- Latitude/Longitude coordinates
- Place ID (for scraping)
- Year Launched (extracted from oldest review)

## 🔍 Web Scraping

### Test Single Clinic

```bash
python test_batch_one_clinic.py
```

This will:
- Scrape one clinic to verify setup
- Show detailed scrolling progress
- Display extracted review dates
- Validate that scrolling is working

### Scrape All Clinics

```bash
python batch_scrape_reviews.py
```

**⚠️ Important Notes:**
- Browser window must **stay focused** (visible and active)
- Takes **10-15 hours** for all 267 clinics
- Best run **overnight** or on a **cloud VM**
- See [VM_SETUP_GUIDE.md](VM_SETUP_GUIDE.md) for cloud deployment

### Why These Limitations?

1. **Headless mode fails** - Google Maps scrolling requires visible browser
2. **Focus required** - Browser windows throttle when unfocused
3. **No parallel scraping** - Only focused window loads new reviews

See [BROWSER_FOCUS_ISSUE.md](BROWSER_FOCUS_ISSUE.md) for detailed explanation.

## 🌐 Cloud VM Deployment (Recommended)

For long-running scrapes, use a cloud VM to free up your local computer:

**Recommended: Google Cloud Platform**
- $300 free credits for new users
- Setup time: 20-30 minutes
- Complete guide: [VM_SETUP_GUIDE.md](VM_SETUP_GUIDE.md)

**Benefits:**
- ✅ Frees your local computer
- ✅ Runs 24/7 unattended
- ✅ Browser stays "focused" on VM
- ✅ Can monitor remotely

## 📊 Output Data Format

Each clinic generates a JSON file in `reviews_data/`:

```json
{
  "clinic_name": "IVF Access Jubilee Hills",
  "place_id": "ChIJ...",
  "city": "Hyderabad",
  "total_reviews_on_gmaps": 2623,
  "total_dates_scraped": 740,
  "scrolls_performed": 37,
  "oldest_review_date": "3 years ago",
  "estimated_launch_year": 2022,
  "estimated_launch_date": "2022-10-22",
  "scraped_at": "2025-10-22T23:15:00",
  "review_dates": [
    "2 months ago",
    "6 months ago",
    "1 year ago",
    "3 years ago"
  ]
}
```

## 🛠️ Technical Details

### Technologies Used
- **Python 3.8+**
- **Streamlit** - Web app framework
- **Folium** - Interactive maps
- **Selenium** - Browser automation
- **Pandas** - Data manipulation
- **Google Places API** - Initial clinic data

### Key Challenges Solved

1. **Headless Mode Failure**
   - Issue: Google Maps scrolling doesn't work in headless Chrome
   - Solution: Run in visible mode with focused window

2. **Dynamic Content Loading**
   - Issue: Reviews load incrementally on scroll
   - Solution: Smart scrolling with container detection

3. **Browser Focus Requirement**
   - Issue: Unfocused windows don't trigger scroll events
   - Solution: Sequential scraping + cloud VM deployment

4. **Data Efficiency**
   - Issue: Storing full reviews = huge files (14K lines)
   - Solution: Extract only dates = 100× smaller files

## 📈 Performance Stats

- **Scraping Speed**: 2-4 minutes per clinic
- **Total Time**: 10-15 hours for 267 clinics
- **Data Size**: ~5KB per clinic (dates only)
- **Success Rate**: ~95% (some clinics have no reviews)

## 🤝 Contributing

Contributions welcome! Feel free to:
- Add more cities
- Improve scraping speed
- Enhance visualizations
- Fix bugs

## 📄 License

MIT License - feel free to use for your projects!

## 🙏 Acknowledgments

- Google Places API for initial clinic data
- Streamlit community for the amazing framework
- Selenium for browser automation

## 📞 Contact

For questions or suggestions, please open an issue on GitHub.

---

**⭐ If you find this project useful, please consider giving it a star!**
