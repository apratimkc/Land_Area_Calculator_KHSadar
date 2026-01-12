"""
Land Area Calculator
Calculate plot/grid areas from Mouja data files.
"""

import json
import os
import re
import math

# Data folder path
DATA_FOLDER = os.path.dirname(os.path.abspath(__file__))

# Mouja files mapping (keys are lowercase for case-insensitive matching)
MOUJA_FILES = {
    "banorgati": "Banorgati.json",
    "chotoboyra": "Chotoboyra.json",
    "helatola": "Helatola.json",
    "tutpara": "Tutpara.json",
    "labonchora": "Labonchora.json",
    "baniakhamar": "Baniakhamar.json"
}

# Display names for moujas
MOUJA_DISPLAY_NAMES = {
    "banorgati": "Banorgati",
    "chotoboyra": "Chotoboyra",
    "helatola": "Helatola",
    "tutpara": "Tutpara",
    "labonchora": "Labonchora",
    "baniakhamar": "Baniakhamar"
}


def parse_multipolygon(geom_str):
    """
    Parse MULTIPOLYGON WKT string and extract coordinates.
    Returns list of polygons, each polygon is a list of (lon, lat) tuples.
    """
    # Extract coordinates from MULTIPOLYGON string
    # Format: MULTIPOLYGON(((lon lat, lon lat, ...)))
    pattern = r'\(\(\((.*?)\)\)\)'
    matches = re.findall(pattern, geom_str)

    polygons = []
    for match in matches:
        coords = []
        # Split by comma and parse each coordinate pair
        pairs = match.split(',')
        for pair in pairs:
            parts = pair.strip().split()
            if len(parts) >= 2:
                lon = float(parts[0])
                lat = float(parts[1])
                coords.append((lon, lat))
        if coords:
            polygons.append(coords)

    return polygons


def calculate_polygon_area_sq_meters(coords):
    """
    Calculate the area of a polygon given coordinates in (lon, lat) format.
    Uses the Shoelace formula with geodesic correction.
    Returns area in square meters.
    """
    if len(coords) < 3:
        return 0.0

    # Earth's radius in meters
    R = 6371000

    # Convert to radians and calculate area using spherical excess formula
    # For small areas, we can use a simpler approach with local projection

    # Get centroid for local projection
    avg_lat = sum(c[1] for c in coords) / len(coords)
    avg_lon = sum(c[0] for c in coords) / len(coords)

    # Convert lat/lon to local meters (equirectangular projection)
    lat_rad = math.radians(avg_lat)

    # Convert coordinates to meters relative to centroid
    coords_m = []
    for lon, lat in coords:
        x = R * math.radians(lon - avg_lon) * math.cos(lat_rad)
        y = R * math.radians(lat - avg_lat)
        coords_m.append((x, y))

    # Shoelace formula for polygon area
    n = len(coords_m)
    area = 0.0
    for i in range(n):
        j = (i + 1) % n
        area += coords_m[i][0] * coords_m[j][1]
        area -= coords_m[j][0] * coords_m[i][1]

    return abs(area) / 2.0


def calculate_multipolygon_area(geom_str):
    """
    Calculate total area of a MULTIPOLYGON in square meters.
    """
    polygons = parse_multipolygon(geom_str)
    total_area = 0.0

    for polygon in polygons:
        total_area += calculate_polygon_area_sq_meters(polygon)

    return total_area


def sq_meters_to_acres(sq_meters):
    """Convert square meters to acres."""
    return sq_meters / 4046.8564224


def sq_meters_to_decimals(sq_meters):
    """Convert square meters to decimals (local Bangladesh unit)."""
    # 1 decimal = 40.4686 sq meters
    return sq_meters / 40.4686


def load_mouja_data(mouja_name):
    """
    Load and parse data from a Mouja file.
    Returns the parsed JSON data or None if file not found.
    """
    mouja_key = mouja_name.lower().strip()

    if mouja_key not in MOUJA_FILES:
        return None

    file_path = os.path.join(DATA_FOLDER, MOUJA_FILES[mouja_key])

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading {file_path}: {e}")
        return None


def find_plot(data, grid_number):
    """
    Find a plot by grid number in the loaded data.
    Returns the plot dict or None if not found.
    """
    grid_str = str(grid_number)

    for plot in data.get('plots', []):
        if str(plot.get('plot_no_en')) == grid_str:
            return plot

    return None


def get_plot_area(mouja_name, grid_number):
    """
    Get the area of a specific plot/grid in a Mouja.
    Returns a dict with area in different units or None if not found.
    """
    mouja_key = mouja_name.lower().strip()
    data = load_mouja_data(mouja_name)

    if data is None:
        available = ', '.join(MOUJA_DISPLAY_NAMES.values())
        return {"error": f"Mouja '{mouja_name}' not found. Available: {available}"}

    plot = find_plot(data, grid_number)

    if plot is None:
        # Get list of available grid numbers
        available_grids = [str(p.get('plot_no_en')) for p in data.get('plots', [])[:10]]
        display_name = MOUJA_DISPLAY_NAMES.get(mouja_key, mouja_name)
        return {"error": f"Grid {grid_number} not found in {display_name}. Sample grids: {', '.join(available_grids)}..."}

    geom = plot.get('geom', '')
    if not geom:
        return {"error": "No geometry data found for this plot"}

    # Calculate area
    area_sq_m = calculate_multipolygon_area(geom)
    area_acres = sq_meters_to_acres(area_sq_m)
    area_decimals = sq_meters_to_decimals(area_sq_m)

    # Get proper display name
    display_name = MOUJA_DISPLAY_NAMES.get(mouja_key, mouja_name.capitalize())

    return {
        "mouja": display_name,
        "grid_number": grid_number,
        "sheet_number": plot.get('sht_no_en', 'N/A'),
        "area_sq_meters": round(area_sq_m, 2),
        "area_acres": round(area_acres, 4),
        "area_decimals": round(area_decimals, 2),
        "area_sq_feet": round(area_sq_m * 10.7639, 2)
    }


def list_available_moujas():
    """List all available Mouja names (display names)."""
    return list(MOUJA_DISPLAY_NAMES.values())


def list_grids_in_mouja(mouja_name):
    """List all grid numbers available in a Mouja."""
    data = load_mouja_data(mouja_name)
    if data is None:
        return []

    grids = []
    for plot in data.get('plots', []):
        grids.append({
            "grid": plot.get('plot_no_en'),
            "sheet": plot.get('sht_no_en')
        })
    return grids


def main():
    """Interactive command-line interface."""
    print("=" * 50)
    print("       LAND AREA CALCULATOR")
    print("=" * 50)
    print("\nAvailable Moujas:")
    for i, mouja in enumerate(MOUJA_DISPLAY_NAMES.values(), 1):
        print(f"  {i}. {mouja}")

    while True:
        print("\n" + "-" * 50)
        mouja_input = input("Enter Mouja name (or 'quit' to exit): ").strip()

        if mouja_input.lower() == 'quit':
            print("Goodbye!")
            break

        grid_input = input("Enter Grid number: ").strip()

        try:
            grid_number = int(grid_input)
        except ValueError:
            print("Error: Grid number must be a valid integer")
            continue

        result = get_plot_area(mouja_input, grid_number)

        if "error" in result:
            print(f"\nError: {result['error']}")
        else:
            print("\n" + "=" * 50)
            print(f"  PLOT INFORMATION")
            print("=" * 50)
            print(f"  Mouja:        {result['mouja']}")
            print(f"  Grid Number:  {result['grid_number']}")
            print(f"  Sheet Number: {result['sheet_number']}")
            print("-" * 50)
            print(f"  AREA:")
            print(f"    {result['area_acres']:.4f} Acres")
            print(f"    {result['area_decimals']:.2f} Decimals")
            print(f"    {result['area_sq_meters']:.2f} Square Meters")
            print(f"    {result['area_sq_feet']:.2f} Square Feet")
            print("=" * 50)


if __name__ == "__main__":
    main()
