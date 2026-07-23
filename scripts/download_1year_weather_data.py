import datetime
import requests
import pandas as pd

# 1. Define location parameters (Default: Abuja, Nigeria)
LATITUDE = 9.0765
LONGITUDE = 7.3986

# 2. Configure Open-Meteo Historical Archive Endpoint
URL = "https://archive-api.open-meteo.com/v1/archive"

# Set 1-year date range (Past 365 days up to latest available archive date)
END_DATE_OBJ = datetime.date.today() - datetime.timedelta(days=2)
START_DATE_OBJ = END_DATE_OBJ - datetime.timedelta(days=365)

START_DATE = START_DATE_OBJ.strftime("%Y-%m-%d")
END_DATE = END_DATE_OBJ.strftime("%Y-%m-%d")

PARAMS = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "start_date": START_DATE,
    "end_date": END_DATE,
    "daily": "temperature_2m_max,temperature_2m_min,rain_sum,relative_humidity_2m_max",
    "timezone": "Africa/Lagos"
}

print(f"Fetching 1 year of climate data ({START_DATE} to {END_DATE}) for ({LATITUDE}, {LONGITUDE})...")

try:
    # 3. Execute HTTP GET request
    response = requests.get(URL, params=PARAMS)
    response.raise_for_status()
    data = response.json()

    # 4. Extract 'daily' dictionary into DataFrame
    daily_data = data.get("daily", {})
    df = pd.DataFrame(daily_data)

    # Rename columns to standard academic naming conventions
    df.columns = ["Date", "Max_Temp_C", "Min_Temp_C", "Rainfall_mm", "Max_Humidity_Pct"]

    # 5. Export clean dataset to CSV
    csv_filename = "nigeria_historical_weather_1year.csv"
    df.to_csv(csv_filename, index=False)

    print(f"\nSuccess! Saved {len(df)} daily records (1 Year) to '{csv_filename}'.")
    print("\nSample Data (First 5 records):")
    print(df.head())
    print("\nSample Data (Latest 5 records):")
    print(df.tail())

except requests.exceptions.RequestException as e:
    print(f"API Error: {e}")
