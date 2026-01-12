import requests
import json
import sys

# Fix Windows console encoding for Unicode characters
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# INSTRUCTIONS:
# 1. Install Python if you haven't: https://www.python.org/downloads/
# 2. Install requests library: pip install requests
# 3. Update the cookies and token below if they expire (copy from new cURL)
# 4. Run: python fetch_map_data.py

# =============================================================================
# CONFIGURATION - Update these values from your cURL command
# =============================================================================

url = "https://map.land.gov.bd/getGeomByCode"

# These cookies might expire - update from a fresh cURL if needed
cookies = {
    "XSRF-TOKEN": "eyJpdiI6IkdZM2xKWjgwZDdQYXpVa0lZTUh1NkE9PSIsInZhbHVlIjoiZmFoS2crWDYxV2RyY1FLeHRraEpBbld4MFRpTHc4Y2JpWkdndEtpdTIrdTVWdzRKLzBQVmNub1RiNVhuR3d2Q3ZqZ0E0NXVvaEdnaUQ1TVpsQ2k5ckxjSGRIWTk5c2IvQU12ZmNjdlZ0Vnc5MGQ3ZFc5cFBGVjhTQUlpbmhxRVIiLCJtYWMiOiJkMWYwODI5MTU4ZTUwYjBjYjZkNzE5OGI0N2VkODE3MTJiMDc3OWRlNDFmYzY4ODY2YTA2NzQ1YjEwNTM0ODYwIiwidGFnIjoiIn0%3D",
    "laravel_session": "eyJpdiI6IjdXRitTdUpaNG5kUkFEZEJFK0FhZEE9PSIsInZhbHVlIjoiYllzMzBFRVRSVlk3ZnNDOVQza0ZLbGwxenY1NEg3Yzhtb3g1bkZVcTFvNnA1akIwY3hlSWE4a0VUTlZCQXlqK21yaXpBZkYrSjhycDdlalRZVFhRMUJtdEhWSGQyWG9TaDhjcG0vRCt0UXRmTmtxVFBpd3JsYUY4VlIxSlRLVWwiLCJtYWMiOiI0MWFhZTc5MTdiMWU1NDEwOWVmNGUzZWYyOGU5MWE0NDQxNzE5ZjA3OTY5MWEzNjg1MjhhZDQ2ZDM3OTJiNzkyIiwidGFnIjoiIn0%3D",
    "cf_clearance": "dty4BKRagDi_qwDRx0R7pm5OZzGv1IPYp8iJz3kCrTM-1768192242-1.2.1.1-CIvacO9b7v8JDDKazhkCipQFOtyyFLiTKp6B_z5kHAEwo2jDXZ5HN6Kxl6v4UyWbbAIe6KJT1ITT0Gi7bCJIP3USTTU4tOK1bdk4183EWIBJ_4xsKq4d3Ngaewir4z3BF2mUnOb_Bcn084HYpcDU6FWTvdRQ_VwU7NWMrc3MyiwnlyMZHpIbYxtKUiXXo0dBvIbGdN6ujrqqq7ooE8DXDahCrUzrFr2a63Zia2isHPo",
}

# POST data - CHANGE THESE VALUES for different areas
data = {
    "level": "forMauza",
    "tableName": "khu_khu",  # This seems to be the district/area code
    "mauzaVal": "404751075003",  # This is the specific Mouza code
    "_token": "NFEJ6pEUhOU6K4tkgo8rby9nRwzQDDqk1ZeRkUL0",  # Update from fresh cURL if needed
    "plotOrLanduse": "plot"  # Or "landuse" if you want land use data
}

headers = {
    "Accept": "*/*",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Origin": "https://map.land.gov.bd",
    "Referer": "https://map.land.gov.bd/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
}

# =============================================================================
# MAIN SCRIPT
# =============================================================================

print("="*70)
print("MAP.LAND.GOV.BD DATA FETCHER")
print("="*70)
print(f"\nFetching data for:")
print(f"  Mouza Code: {data['mauzaVal']}")
print(f"  Table: {data['tableName']}")
print(f"  Type: {data['plotOrLanduse']}")
print()

try:
    # Note: verify=False is used because map.land.gov.bd has SSL certificate issues
    # This is acceptable for this specific government site
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    response = requests.post(url, headers=headers, cookies=cookies, data=data, timeout=30, verify=False)
    
    if response.status_code == 200:
        print(f"✓ SUCCESS!")
        print(f"  Status: {response.status_code}")
        print(f"  Size: {len(response.content):,} bytes ({len(response.content)/1024/1024:.2f} MB)")
        
        try:
            json_data = response.json()
            
            # Show what we got
            print(f"\n📊 DATA SUMMARY:")
            if 'plots' in json_data:
                print(f"  Plots: {len(json_data['plots']):,}")
            if 'sheets' in json_data:
                print(f"  Sheets: {len(json_data['sheets'])}")
            if 'landuse' in json_data:
                print(f"  Land Use: {len(json_data['landuse'])}")
            if 'zonning' in json_data:
                print(f"  Zoning: {len(json_data['zonning'])}")
                
            # Save to file
            output_file = f"map_data_{data['mauzaVal']}.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, ensure_ascii=False, indent=2)
            
            print(f"\n✓ Data saved to: {output_file}")
            print(f"\nYou can now use this file to calculate plot areas!")
            
        except json.JSONDecodeError:
            print("\n⚠ Response is not valid JSON")
            output_file = f"map_data_{data['mauzaVal']}.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(response.text)
            print(f"Saved raw response to: {output_file}")
            print(f"First 500 chars: {response.text[:500]}")
            
    elif response.status_code == 419:
        print(f"\n✗ ERROR: Token expired (419)")
        print("Solution: Get a fresh cURL command and update the _token and cookies")
        
    elif response.status_code == 403:
        print(f"\n✗ ERROR: Forbidden (403)")
        print("Solution: Get a fresh cURL command with updated cf_clearance cookie")
        
    else:
        print(f"\n✗ ERROR: Status {response.status_code}")
        print(f"Response: {response.text[:500]}")
        
except requests.exceptions.Timeout:
    print("\n✗ ERROR: Request timed out")
    print("The dataset might be very large. Try increasing timeout or download in browser.")
    
except requests.exceptions.RequestException as e:
    print(f"\n✗ ERROR: {e}")
    
print("\n" + "="*70)
