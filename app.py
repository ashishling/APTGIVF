import streamlit as st
import pandas as pd
import folium
from folium.plugins import MarkerCluster
from streamlit_folium import st_folium
import numpy as np

# Page configuration
st.set_page_config(
    page_title="IVF Clinics Finder",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #7f8c8d;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #3498db;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">🏥 IVF Clinics Finder</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Explore and find the best IVF clinics across India</p>', unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('ivf_clinics_list.csv')
    df_clean = df.dropna(subset=['Latitude', 'Longitude'])
    return df_clean

def detect_brand(clinic_name):
    """Detect which brand/chain a clinic belongs to based on its name"""
    if pd.isna(clinic_name):
        return 'Independent'
    
    clinic_name_lower = clinic_name.lower()
    
    # Check for major brands (order matters - check most specific first)
    if 'nova ivf' in clinic_name_lower or 'nova fertility' in clinic_name_lower:
        return 'Nova IVF'
    elif 'indira ivf' in clinic_name_lower:
        return 'Indira IVF'
    elif 'oasis fertility' in clinic_name_lower or 'oasis ivf' in clinic_name_lower:
        return 'Oasis Fertility'
    elif 'hegde fertility' in clinic_name_lower or 'hegde ivf' in clinic_name_lower:
        return 'Hegde Fertility'
    elif 'padmaja' in clinic_name_lower and ('ivf' in clinic_name_lower or 'fertility' in clinic_name_lower):
        return 'Dr Padmaja'
    elif 'art fertility' in clinic_name_lower:
        return 'ART Fertility'
    elif 'ferty9' in clinic_name_lower:
        return 'Ferty9'
    else:
        return 'Independent'

df = load_data()
# Add brand column
df['Brand'] = df['Clinic Name'].apply(detect_brand)

# Sidebar filters
st.sidebar.header("🔍 Filter Options")

# Brand/Chain filter
st.sidebar.subheader("🏢 Filter by Brand/Chain")
all_brands = sorted(df['Brand'].unique().tolist())
# Move 'Independent' to the end if it exists
if 'Independent' in all_brands:
    all_brands.remove('Independent')
    all_brands.append('Independent')

selected_brands = st.sidebar.multiselect(
    "Select Brand(s)",
    options=all_brands,
    default=all_brands,
    help="Select one or more clinic chains to display"
)

st.sidebar.markdown("---")

# City filter
cities = ['All'] + sorted(df['City Search'].unique().tolist())
selected_city = st.sidebar.selectbox("Select City", cities)

# Minimum number of ratings filter
min_ratings = st.sidebar.slider(
    "Minimum Number of Ratings",
    min_value=0,
    max_value=int(df['Total Ratings'].max()),
    value=0,
    step=50,
    help="Filter clinics by minimum number of reviews"
)

# Minimum rating score filter
min_rating_score = st.sidebar.slider(
    "Minimum Rating Score",
    min_value=0.0,
    max_value=5.0,
    value=0.0,
    step=0.1,
    help="Filter clinics by minimum rating score"
)

# Has website filter
has_website = st.sidebar.checkbox("Only show clinics with website", value=False)

# Has phone filter
has_phone = st.sidebar.checkbox("Only show clinics with phone number", value=False)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🏢 Major Chains")
brand_counts = df['Brand'].value_counts()
for brand, count in brand_counts.head(7).items():
    if brand != 'Independent':
        st.sidebar.markdown(f"**{brand}:** {count} clinics")

st.sidebar.markdown("---")
st.sidebar.markdown("### 🗺️ Map Legend")
st.sidebar.markdown("""
**Review Count Badges:**
- 🔴 Red badge = Number of reviews
- Larger badge = More reviews (hotspot!)
- Format: 1.5k = 1,500 reviews

**Pin Colors by City:**
- 🔵 Blue = Hyderabad
- 🟢 Green = Karimnagar  
- 🟠 Orange = Warangal
- 🟣 Purple = Kurnool
- 🔴 Red = Vijayawada
- 🔵 Dark Blue = Visakhapatnam
- 🔴 Dark Red = Tirupati
""")

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 About the Data")
st.sidebar.info(f"Total clinics in database: **{len(df)}**")

# Apply filters
filtered_df = df.copy()

# Brand filter
if selected_brands:
    filtered_df = filtered_df[filtered_df['Brand'].isin(selected_brands)]

if selected_city != 'All':
    filtered_df = filtered_df[filtered_df['City Search'] == selected_city]

filtered_df = filtered_df[filtered_df['Total Ratings'] >= min_ratings]
filtered_df = filtered_df[filtered_df['Rating'] >= min_rating_score]

if has_website:
    filtered_df = filtered_df[filtered_df['Website'].notna()]

if has_phone:
    filtered_df = filtered_df[filtered_df['Phone'].notna()]

# Display metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📍 Clinics Found", len(filtered_df))

with col2:
    avg_rating = filtered_df['Rating'].mean() if len(filtered_df) > 0 else 0
    st.metric("⭐ Average Rating", f"{avg_rating:.2f}")

with col3:
    total_reviews = filtered_df['Total Ratings'].sum() if len(filtered_df) > 0 else 0
    st.metric("💬 Total Reviews", f"{int(total_reviews):,}")

with col4:
    cities_count = filtered_df['City Search'].nunique()
    st.metric("🏙️ Cities Covered", cities_count)

st.markdown("---")

# Map visualization
if len(filtered_df) > 0:
    # Calculate center
    center_lat = filtered_df['Latitude'].mean()
    center_lon = filtered_df['Longitude'].mean()
    
    # Define colors for different cities
    city_colors = {
        'Hyderabad': 'blue',
        'Karimnagar': 'green',
        'Warangal': 'orange',
        'Kurnool': 'purple',
        'Vijayawada': 'red',
        'Visakhapatnam': 'darkblue',
        'Tirupati': 'darkred'
    }
    
    # Create map
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=8 if selected_city != 'All' else 7,
        tiles='OpenStreetMap'
    )
    
    # Add markers (no clustering to show individual counts)
    for idx, row in filtered_df.iterrows():
        clinic_name = row['Clinic Name']
        brand = row['Brand']
        address = row['Address']
        phone = row['Phone'] if pd.notna(row['Phone']) else 'N/A'
        website = row['Website'] if pd.notna(row['Website']) else 'N/A'
        rating = row['Rating'] if pd.notna(row['Rating']) else 'N/A'
        total_ratings = int(row['Total Ratings']) if pd.notna(row['Total Ratings']) else 0
        city = row['City Search']
        
        # Add brand badge if it's a chain
        brand_badge = f'<span style="background-color: #3498db; color: white; padding: 2px 8px; border-radius: 3px; font-size: 11px; font-weight: bold;">{brand}</span>' if brand != 'Independent' else ''
        
        # Create popup HTML
        popup_html = f"""
        <div style="font-family: Arial; width: 300px;">
            <h4 style="color: #2c3e50; margin-bottom: 10px;">{clinic_name}</h4>
            {brand_badge}
            <hr style="margin: 5px 0;">
            <p><b>Brand:</b> {brand}</p>
            <p><b>City:</b> {city}</p>
            <p><b>Address:</b> {address}</p>
            <p><b>Phone:</b> {phone}</p>
            <p><b>Rating:</b> ⭐ {rating} ({total_ratings} reviews)</p>
            <p><b>Website:</b> <a href="{website}" target="_blank">Visit Website</a></p>
        </div>
        """
        
        color = city_colors.get(city, 'gray')
        
        # Determine size based on review count (for visual emphasis)
        if total_ratings > 2000:
            size_class = 'large'
            font_size = '14px'
            badge_size = '28px'
        elif total_ratings > 500:
            size_class = 'medium'
            font_size = '12px'
            badge_size = '24px'
        else:
            size_class = 'small'
            font_size = '10px'
            badge_size = '20px'
        
        # Format review count for display
        if total_ratings >= 1000:
            review_display = f"{total_ratings/1000:.1f}k"
        else:
            review_display = str(total_ratings)
        
        # Create custom icon with review count badge
        icon_html = f"""
        <div style="position: relative; display: inline-block;">
            <i class="glyphicon glyphicon-plus-sign" style="color: {color}; font-size: 24px;"></i>
            <div style="
                position: absolute;
                top: -8px;
                right: -8px;
                background-color: #e74c3c;
                color: white;
                border-radius: 50%;
                width: {badge_size};
                height: {badge_size};
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: {font_size};
                font-weight: bold;
                border: 2px solid white;
                box-shadow: 0 2px 4px rgba(0,0,0,0.3);
            ">
                {review_display}
            </div>
        </div>
        """
        
        folium.Marker(
            location=[row['Latitude'], row['Longitude']],
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=f"{clinic_name}<br>⭐ {rating} | 💬 {total_ratings} reviews",
            icon=folium.DivIcon(html=icon_html)
        ).add_to(m)
    
    # Display map
    st.subheader("🗺️ Interactive Map")
    st.markdown("""
    📍 **Each pin shows:**
    - Red badge with **review count** (larger badges = supply hotspots with more reviews)
    - Color indicating **city**
    - Hover for clinic details, click for full information
    """)
    st_folium(m, width=None, height=600)
    
    # Display data table
    st.markdown("---")
    st.subheader("📋 Clinic Details")
    
    # Prepare display dataframe
    display_df = filtered_df[['Clinic Name', 'Brand', 'City Search', 'Address', 'Phone', 'Rating', 'Total Ratings', 'Website']].copy()
    display_df.columns = ['Clinic Name', 'Brand/Chain', 'City', 'Address', 'Phone', 'Rating ⭐', 'Reviews 💬', 'Website']
    
    # Sort by rating and total ratings
    display_df = display_df.sort_values(['Rating ⭐', 'Reviews 💬'], ascending=[False, False])
    
    # Display table
    st.dataframe(
        display_df,
        width='stretch',
        hide_index=True,
        column_config={
            "Website": st.column_config.LinkColumn("Website", display_text="Visit")
        }
    )
    
    # Download option
    csv = display_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv,
        file_name=f"ivf_clinics_filtered_{selected_city.lower().replace(' ', '_')}.csv",
        mime="text/csv",
    )
    
    # Statistics by city and brand
    if selected_city == 'All':
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("---")
            st.subheader("📊 Statistics by City")
            
            city_stats = filtered_df.groupby('City Search').agg({
                'Clinic Name': 'count',
                'Rating': 'mean',
                'Total Ratings': 'sum'
            }).round(2)
            city_stats.columns = ['Number of Clinics', 'Average Rating', 'Total Reviews']
            city_stats = city_stats.sort_values('Number of Clinics', ascending=False)
            
            st.dataframe(city_stats, width='stretch')
        
        with col2:
            st.markdown("---")
            st.subheader("🏢 Statistics by Brand/Chain")
            
            brand_stats = filtered_df.groupby('Brand').agg({
                'Clinic Name': 'count',
                'Rating': 'mean',
                'Total Ratings': 'sum'
            }).round(2)
            brand_stats.columns = ['Number of Clinics', 'Average Rating', 'Total Reviews']
            brand_stats = brand_stats.sort_values('Number of Clinics', ascending=False)
            
            st.dataframe(brand_stats, width='stretch')

else:
    st.warning("⚠️ No clinics found matching your filter criteria. Please adjust the filters.")
    st.info("💡 Try reducing the minimum number of ratings or minimum rating score.")

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #7f8c8d; padding: 1rem;">
        <p>Data source: Google Maps | Last updated: 2025</p>
        <p>Made with ❤️ using Streamlit</p>
    </div>
""", unsafe_allow_html=True)

