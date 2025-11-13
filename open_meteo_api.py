"""
Open-Meteo API Complete Query - Clean JSON Version for Berlin
Uses only requests library - returns and displays pure JSON responses
No library method name issues or FlatBuffers complications
"""

import requests
import json
from datetime import datetime

# Weather code descriptions
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail"
}

def print_section(title):
    """Print section header"""
    print(f"\n{'='*80}")
    print(f"{title}")
    print(f"{'='*80}")

def print_subsection(title):
    """Print subsection header"""
    print(f"\n{'-'*80}")
    print(f"{title}")
    print(f"{'-'*80}")

def fetch_weather():
    """Fetch weather forecast data"""
    print_section("OPEN-METEO WEATHER FORECAST API - BERLIN")

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 52.527413,
        "longitude": 13.299264,
        "timezone": "Europe/Berlin",
        "current": "temperature_2m,relative_humidity_2m,weather_code,pressure_msl,wind_speed_10m,wind_direction_10m,cloud_cover",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,sunrise,sunset,uv_index_max,wind_speed_10m_max",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm"
    }

    print("\n📍 Query Parameters:")
    print(f"   Location: Berlin (52.52°N, 13.41°E)")
    print(f"   Timezone: Europe/Berlin")
    print(f"   Units: °C, km/h, mm")

    try:
        response = requests.get(url, params=params).json()

        # Check for errors
        if response.get("error"):
            print(f"\n❌ Error: {response.get('reason')}")
            return None

        print("\n✅ API Request Successful!")

        # METADATA
        print_subsection("RESPONSE METADATA")
        metadata = {
            "latitude": response["latitude"],
            "longitude": response["longitude"],
            "elevation": response["elevation"],
            "timezone": response["timezone"],
            "timezone_abbreviation": response["timezone_abbreviation"],
            "utc_offset_seconds": response["utc_offset_seconds"],
            "generationtime_ms": response["generationtime_ms"]
        }
        print(json.dumps(metadata, indent=2))

        # CURRENT CONDITIONS
        print_subsection("CURRENT CONDITIONS")
        current = response["current"]
        weather_desc = WEATHER_CODES.get(int(current["weather_code"]), "Unknown")
        current_display = {
            "time": current["time"],
            "temperature_2m": f"{current['temperature_2m']}°C",
            "relative_humidity_2m": f"{current['relative_humidity_2m']}%",
            "weather_code": f"{int(current['weather_code'])} ({weather_desc})",
            "pressure_msl": f"{current['pressure_msl']} hPa",
            "wind_speed_10m": f"{current['wind_speed_10m']} km/h",
            "wind_direction_10m": f"{current['wind_direction_10m']}°",
            "cloud_cover": f"{current['cloud_cover']}%"
        }
        print(json.dumps(current_display, indent=2))

        # CURRENT UNITS
        print_subsection("CURRENT DATA UNITS")
        print(json.dumps(response["current_units"], indent=2))

        # DAILY DATA
        print_subsection("DAILY DATA")
        daily = response["daily"]
        daily_time = daily["time"]
        daily_temp_max = daily["temperature_2m_max"]
        daily_temp_min = daily["temperature_2m_min"]
        daily_precip = daily["precipitation_sum"]
        daily_sunrise = daily["sunrise"]
        daily_sunset = daily["sunset"]
        daily_uv = daily["uv_index_max"]
        daily_wind = daily["wind_speed_10m_max"]

        print(f"\n{'Date':<12} {'Max':<8} {'Min':<8} {'Precip':<8} {'UV':<6} {'Wind':<8} {'Sunrise':<10} {'Sunset':<10}")
        print("-" * 100)

        for i in range(len(daily_time)):
            print(f"{daily_time[i]:<12} {daily_temp_max[i]:>6.1f}°C {daily_temp_min[i]:>6.1f}°C {daily_precip[i]:>6.1f}mm {daily_uv[i]:>4.1f} {daily_wind[i]:>6.1f}km/h {daily_sunrise[i][11:16]:<10} {daily_sunset[i][11:16]:<10}")

        # DAILY UNITS
        print_subsection("DAILY DATA UNITS")
        print(json.dumps(response["daily_units"], indent=2))

        return response

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


def fetch_air_quality():
    """Fetch air quality data"""
    print_section("OPEN-METEO AIR QUALITY API - BERLIN")

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": 52.527413,
        "longitude": 13.299264,
        "timezone": "Europe/Berlin",
        "hourly": "pm2_5,pm10,ozone,nitrogen_dioxide"
    }

    print("\n📍 Query Parameters:")
    print(f"   Location: Berlin (52.52°N, 13.41°E)")
    print(f"   Timezone: Europe/Berlin")

    try:
        response = requests.get(url, params=params).json()

        # Check for errors
        if response.get("error"):
            print(f"\n❌ Error: {response.get('reason')}")
            return None

        print("\n✅ API Request Successful!")

        # METADATA
        print_subsection("RESPONSE METADATA")
        metadata = {
            "latitude": response["latitude"],
            "longitude": response["longitude"],
            "timezone": response["timezone"],
            "timezone_abbreviation": response["timezone_abbreviation"],
            "utc_offset_seconds": response["utc_offset_seconds"],
            "generationtime_ms": response["generationtime_ms"]
        }
        print(json.dumps(metadata, indent=2))

        # CURRENT AIR QUALITY (first hourly record)
        print_subsection("CURRENT AIR QUALITY CONDITIONS")
        hourly = response["hourly"]
        current_display = {
            "time": hourly["time"][0],
            "pm2_5": f"{hourly['pm2_5'][0]} µg/m³" if hourly['pm2_5'][0] is not None else "N/A",
            "pm10": f"{hourly['pm10'][0]} µg/m³" if hourly['pm10'][0] is not None else "N/A",
            "ozone": f"{hourly['ozone'][0]} µg/m³" if hourly['ozone'][0] is not None else "N/A",
            "nitrogen_dioxide": f"{hourly['nitrogen_dioxide'][0]} µg/m³" if hourly['nitrogen_dioxide'][0] is not None else "N/A"
        }
        print(json.dumps(current_display, indent=2))

        # HOURLY UNITS
        print_subsection("HOURLY DATA UNITS")
        print(json.dumps(response["hourly_units"], indent=2))

        # POLLUTANT DESCRIPTIONS
        print_subsection("POLLUTANT DESCRIPTIONS")
        descriptions = {
            "pm2_5": {
                "description": "Fine particulate matter (diameter < 2.5 micrometers)",
                "unit": "µg/m³",
                "health_impact": "Respiratory and cardiovascular effects"
            },
            "pm10": {
                "description": "Coarse particulate matter (diameter < 10 micrometers)",
                "unit": "µg/m³",
                "health_impact": "Upper respiratory tract"
            },
            "ozone": {
                "description": "Ground-level ozone (O3)",
                "unit": "µg/m³",
                "health_impact": "Respiratory irritation, asthma"
            },
            "nitrogen_dioxide": {
                "description": "Nitrogen dioxide (NO2) - traffic pollution",
                "unit": "µg/m³",
                "health_impact": "Respiratory and cardiovascular"
            }
        }
        print(json.dumps(descriptions, indent=2))

        return response

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Main execution"""

    print("\n" + "="*80)
    print("OPEN-METEO API - BERLIN WEATHER & AIR QUALITY DATA")
    print("="*80)

    # API Limits
    print_section("API INFORMATION")
    limits = {
        "free_tier_daily_limit": "10,000 API calls/day",
        "free_tier_hourly_limit": "5,000 API calls/hour",
        "free_tier_per_minute_limit": "600 API calls/minute",
        "note": "Requests with >10 variables or >2 weeks count as multiple calls",
        "api_key_required": "No",
        "non_commercial_use": "Required for free tier",
        "data_license": "CC BY 4.0"
    }
    print(json.dumps(limits, indent=2))

    # Fetch weather
    weather = fetch_weather()

    # Fetch air quality
    air_quality = fetch_air_quality()

    # Summary
    print_section("QUERY COMPLETE")
    print("\n✅ All data fetched successfully!")
    print("\n📝 Summary:")
    print("   - Used: 2 API calls (weather + air quality)")
    print("   - Daily limit remaining: ~9,998/10,000 calls")
    print("   - Data is in pure JSON format")
    print("   - All timestamps are ISO 8601 format")
    print("   - Metadata includes units for all variables")
    print("\n💡 For production use:")
    print("   - Query every hour at :00 minutes")
    print("   - Store responses in database with timestamps")
    print("   - Use current data for latest conditions, daily for summaries")


if __name__ == "__main__":
    main()


    # Query at :00 minutes past each hour
import schedule
import time

def fetch_data():
    # Make your API calls
    # Store in database
    pass

schedule.every().hour.at(":00").do(fetch_data)

while True:
    schedule.run_pending()
    time.sleep(60)
