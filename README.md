# Land Area Calculator - KH Sadar

A tool to calculate land plot areas from Bangladesh's map.land.gov.bd geometry data.

## Features

- Calculate plot/grid areas from MULTIPOLYGON geometry data
- Support for multiple Moujas (villages)
- Area output in multiple units: Acres, Decimals, Square Meters, Square Feet
- Both Python CLI and Web-based interfaces

## Available Moujas

1. Banorgati
2. Baniakhamar
3. Chotoboyra
4. Helatola
5. Labonchora
6. Tutpara

## Usage

### Web Version (Recommended)

1. Open `calculator_standalone.html` in your browser
2. Click to load the `.json` data files
3. Select a Mouja and enter the Grid number
4. Click "Calculate Area"

### Python CLI Version

```bash
# Install Python from https://www.python.org/downloads/
python land_area_calculator.py
```

### As a Python Module

```python
from land_area_calculator import get_plot_area

result = get_plot_area('Baniakhamar', 123)
print(result)
# {'mouja': 'Baniakhamar', 'grid_number': 123, 'sheet_number': '001',
#  'area_acres': 0.1234, 'area_decimals': 5.00, ...}
```

## Fetching New Mouja Data

Use `fetch_map_data.py` to download data for additional Moujas from map.land.gov.bd:

1. Get a fresh cURL command from the website (browser DevTools)
2. Update the cookies and token in `fetch_map_data.py`
3. Change the `mauzaVal` to the desired Mouja code
4. Run: `python fetch_map_data.py`

```bash
pip install requests
python fetch_map_data.py
```

## Files

| File | Description |
|------|-------------|
| `calculator_standalone.html` | Web-based calculator (works offline) |
| `land_area_calculator.py` | Python CLI and module |
| `fetch_map_data.py` | Script to fetch new Mouja data |
| `*.json` | Mouja geometry data files |

## Data Source

Geometry data is sourced from [map.land.gov.bd](https://map.land.gov.bd)
