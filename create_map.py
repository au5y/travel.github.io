import pandas as pd
import folium
from folium.plugins import AntPath

# --- 1. Load the Data ---
try:
    df = pd.read_csv('Location and Method of Travel 2025 - Sheet1.csv')
    df.columns = ['location_name', 'latitude', 'longitude', 'method_of_travel']
except FileNotFoundError:
    print("Error: The CSV file was not found.")
    exit()
except Exception as e:
    print(f"Error reading the CSV file. It should have 4 columns. Error: {e}")
    exit()

# --- 2. Prepare the Data ---
df.dropna(subset=['latitude', 'longitude'], inplace=True)
df.reset_index(drop=True, inplace=True)

# --- 3. Create the Base Map ---
if not df.empty:
    map_center = [df['latitude'].mean(), df['longitude'].mean()]
    travel_map = folium.Map(location=map_center, zoom_start=4, tiles="CartoDB positron")

    # --- 4. Add Markers and Animated Routes ---
    
    # First, add markers for all locations so they appear on the map
    for i in range(len(df)):
        point = df.iloc[i]
        color = 'blue' if point['method_of_travel'] == 'Car' else 'red'
        icon = 'car' if point['method_of_travel'] == 'Car' else 'plane'
        folium.Marker(
            location=[point['latitude'], point['longitude']],
            popup=f"<b>{point['location_name']}</b>",
            icon=folium.Icon(color=color, icon=icon, prefix='fa')
        ).add_to(travel_map)

    # Next, create the animated routes between locations
    for i in range(len(df) - 1):
        start_point = df.iloc[i]
        end_point = df.iloc[i+1]
        
        # Define the path for this leg of the journey
        path_coordinates = [
            [start_point['latitude'], start_point['longitude']],
            [end_point['latitude'], end_point['longitude']]
        ]
        
        # Customize the animation based on travel type
        # Slower animation (higher delay) for planes, faster for cars
        delay = 800 if end_point['method_of_travel'] == 'Plane' else 400
        
        # Create and add the animated path to the map
        AntPath(
            locations=path_coordinates,
            delay=delay,
            dash_array=[20, 30], # Defines the moving dashes
            color='red',
            weight=5
        ).add_to(travel_map)


    # --- 5. Save the Final Map ---
    travel_map.save('antpath_travel_map.html')
    print("Success! Your new animated map 'antpath_travel_map.html' has been created.")

else:
    print("Could not generate map. The data file might be empty.")