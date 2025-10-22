import pandas as pd
import folium
from folium.plugins import MarkerCluster
import numpy as np

# Read the CSV file
df = pd.read_csv('ivf_clinics_list.csv')

# Remove rows with missing latitude or longitude
df_clean = df.dropna(subset=['Latitude', 'Longitude'])

print(f"Total clinics in CSV: {len(df)}")
print(f"Clinics with valid coordinates: {len(df_clean)}")
print(f"\nClinics by city:")
print(df_clean['City Search'].value_counts())

# Calculate the center of the map (average of all coordinates)
center_lat = df_clean['Latitude'].mean()
center_lon = df_clean['Longitude'].mean()

print(f"\nMap center: ({center_lat:.4f}, {center_lon:.4f})")

# Create a base map
m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='OpenStreetMap'
)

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

# Create marker clusters for better performance and visualization
marker_cluster = MarkerCluster().add_to(m)

# Add markers for each clinic
for idx, row in df_clean.iterrows():
    # Get clinic details
    clinic_name = row['Clinic Name']
    address = row['Address']
    phone = row['Phone'] if pd.notna(row['Phone']) else 'N/A'
    website = row['Website'] if pd.notna(row['Website']) else 'N/A'
    rating = row['Rating'] if pd.notna(row['Rating']) else 'N/A'
    total_ratings = row['Total Ratings'] if pd.notna(row['Total Ratings']) else 'N/A'
    city = row['City Search']
    
    # Create popup HTML
    popup_html = f"""
    <div style="font-family: Arial; width: 300px;">
        <h4 style="color: #2c3e50; margin-bottom: 10px;">{clinic_name}</h4>
        <hr style="margin: 5px 0;">
        <p><b>City:</b> {city}</p>
        <p><b>Address:</b> {address}</p>
        <p><b>Phone:</b> {phone}</p>
        <p><b>Rating:</b> ⭐ {rating} ({total_ratings} reviews)</p>
        <p><b>Website:</b> <a href="{website}" target="_blank">Visit Website</a></p>
    </div>
    """
    
    # Get color based on city
    color = city_colors.get(city, 'gray')
    
    # Create marker
    folium.Marker(
        location=[row['Latitude'], row['Longitude']],
        popup=folium.Popup(popup_html, max_width=300),
        tooltip=clinic_name,
        icon=folium.Icon(color=color, icon='plus-sign', prefix='glyphicon')
    ).add_to(marker_cluster)

# Add a legend
legend_html = '''
<div style="position: fixed; 
     top: 10px; right: 10px; width: 200px; height: auto; 
     background-color: white; z-index:9999; font-size:14px;
     border:2px solid grey; border-radius: 5px; padding: 10px">
     <h4 style="margin-top:0">IVF Clinics by City</h4>
     <p><i class="glyphicon glyphicon-plus-sign" style="color:blue"></i> Hyderabad</p>
     <p><i class="glyphicon glyphicon-plus-sign" style="color:green"></i> Karimnagar</p>
     <p><i class="glyphicon glyphicon-plus-sign" style="color:orange"></i> Warangal</p>
     <p><i class="glyphicon glyphicon-plus-sign" style="color:purple"></i> Kurnool</p>
     <p><i class="glyphicon glyphicon-plus-sign" style="color:red"></i> Vijayawada</p>
     <p><i class="glyphicon glyphicon-plus-sign" style="color:darkblue"></i> Visakhapatnam</p>
     <p><i class="glyphicon glyphicon-plus-sign" style="color:darkred"></i> Tirupati</p>
     <hr style="margin: 10px 0;">
     <p><b>Total Clinics:</b> {}</p>
</div>
'''.format(len(df_clean))

m.get_root().html.add_child(folium.Element(legend_html))

# Save the map
output_file = 'ivf_clinics_map.html'
m.save(output_file)

print(f"\n✓ Map saved successfully as '{output_file}'")
print(f"✓ Open this file in your browser to view the interactive map!")
print(f"\nStatistics:")
print(f"- Total clinics plotted: {len(df_clean)}")
print(f"- Average rating: {df_clean['Rating'].mean():.2f}")
print(f"- Total reviews: {df_clean['Total Ratings'].sum():.0f}")

