import time
import requests
import pandas as pd

LATITUDE = 9.0765
LONGITUDE = 7.3986
URL = "https://archive-api.open-meteo.com/v1/archive"

csv_filename = "nigeria_11year_historical_weather_2013_2023.csv"
yearly_dfs = []

print(f"Fetching 11 Full Years (2013-2023) year-by-year for maximum reliability...")

for year in range(2013, 2024):
    start_date = f"{year}-01-01"
    end_date = f"{year}-12-31"
    
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_max,temperature_2m_min,rain_sum,relative_humidity_2m_max",
        "timezone": "Africa/Lagos"
    }

    print(f" -> Downloading year {year} ({start_date} to {end_date})...")
    
    success = False
    for attempt in range(3):
        try:
            response = requests.get(URL, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            df_year = pd.DataFrame(data["daily"])
            df_year.columns = ["Date", "Max_Temp_C", "Min_Temp_C", "Rainfall_mm", "Max_Humidity_Pct"]
            yearly_dfs.append(df_year)
            success = True
            break
        except Exception as e:
            print(f"    Warning: Attempt {attempt + 1} failed ({e}). Retrying...")
            time.sleep(2)
            
    if not success:
        print(f"Error: Failed to fetch data for year {year}")

if yearly_dfs:
    final_df = pd.concat(yearly_dfs, ignore_index=True)
    final_df.to_csv(csv_filename, index=False)
    print(f"\nSuccess! Saved total {len(final_df)} daily records (11 Full Years) to '{csv_filename}'.")
    print("\nSample Data (First 5 records):")
    print(final_df.head())
    print("\nSample Data (Latest 5 records):")
    print(final_df.tail())
