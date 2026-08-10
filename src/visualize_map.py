def create_network_map(leak_list):
    import pandas as pd
    import folium
    import config
    
    try:
        locations = pd.read_csv(str(config.LOCATIONS_FILE))
    except FileNotFoundError:
        print("ERROR: Pipe locations file not found at data/locations/chennai_pipes.csv")
        raise
    except Exception as e:
        print(f"ERROR: Failed to load locations data: {e}")
        raise
    
    try:
        locations.columns = locations.columns.str.strip()

        m = folium.Map(
            location=[config.MAP_CENTER_LAT, config.MAP_CENTER_LON],
            zoom_start=config.MAP_ZOOM_START
        )

        for pipe_id, risk in leak_list:

            row = locations[locations['Pipe_ID'] == pipe_id]
            if row.empty:
                continue

            lat = row['Latitude'].values[0]
            lon = row['Longitude'].values[0]

            # Use config for color determination
            color = config.get_map_color(risk)

            folium.Marker(
                location=[lat, lon],
                popup=f"{pipe_id} | Risk: {risk:.2f}",
                icon=folium.Icon(color=color)
            ).add_to(m)

        config.ensure_directories()
        m.save(str(config.NETWORK_MAP_FILE))
    
    except Exception as e:
        print(f"ERROR: Map visualization failed: {e}")
        raise