#!/usr/bin/env python3
"""
Open-Meteo MQTT Device Simulator
Acts as a virtual device that fetches weather and air quality data from Open-Meteo API
and publishes via MQTT just like the ESP32 sensor hub.
"""

import requests
import json
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import paho.mqtt.client as mqtt
import os
import schedule

from dotenv import load_dotenv
load_dotenv()

# Configuration
DEVICE_ID = os.getenv("DEVICE_ID")
DEVICE_NAME = os.getenv("DEVICE_NAME")
DEVICE_LOCATION = os.getenv("DEVICE_LOCATION")
MQTT_BROKER = os.getenv("MQTT_BROKER")
MQTT_PORT = int(os.getenv("MQTT_PORT"))
MQTT_USERNAME = None  # Set if required
MQTT_PASSWORD = None  # Set if required

# Open-Meteo API Configuration
LATITUDE = 52.527413
LONGITUDE = 13.299264
TIMEZONE = "Europe/Berlin"

# Weather codes lookup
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

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OpenMeteoMQTTDevice:
    """Virtual device that publishes Open-Meteo data via MQTT"""

    def __init__(self):
        self.client = mqtt.Client(client_id=f"{DEVICE_ID}_client")
        self.connected = False
        self.uptime_start = time.time()

        # Setup MQTT callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_publish = self._on_publish

        # Enable automatic reconnection
        self.client.reconnect_delay_set(min_delay=1, max_delay=120)

        # Setup auth if needed
        if MQTT_USERNAME and MQTT_PASSWORD:
            self.client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

    def _on_connect(self, client, userdata, flags, rc):
        """Callback for when the client connects to the broker"""
        if rc == 0:
            logger.info(f"Connected to MQTT broker at {MQTT_BROKER}:{MQTT_PORT}")
            self.connected = True
            # Publish capabilities and online status
            self._publish_capabilities()
            self._publish_status("online")
        else:
            logger.error(f"Failed to connect to MQTT broker, return code {rc}")
            self.connected = False

    def _on_disconnect(self, client, userdata, rc):
        """Callback for when the client disconnects"""
        logger.warning(f"Disconnected from MQTT broker, return code {rc}")
        self.connected = False

    def _on_publish(self, client, userdata, mid):
        """Callback for when a message is published"""
        logger.debug(f"Message {mid} published successfully")

    def connect(self):
        """Connect to MQTT broker"""
        try:
            logger.info(f"Connecting to MQTT broker at {MQTT_BROKER}:{MQTT_PORT}")
            self.client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
            self.client.loop_start()
        except Exception as e:
            logger.error(f"Failed to connect to MQTT broker: {e}")
            raise

    def disconnect(self):
        """Disconnect from MQTT broker"""
        if self.connected:
            self._publish_status("offline")
        self.client.loop_stop()
        self.client.disconnect()
        logger.info("Disconnected from MQTT broker")

    def _publish_capabilities(self):
        """Publish device capabilities (retained message)"""
        topic = f"devices/{DEVICE_ID}/capabilities"
        capabilities = {
            "device_id": DEVICE_ID,
            "device_name": DEVICE_NAME,
            "firmware_version": "1.0.0",
            "device_location": DEVICE_LOCATION,
            "sensors": ["weather_data_ber", "air_quality_ber"],
            "actuators": [],
            "metadata": {
                "weather_data_ber": {
                    "type": "multi_value",
                    "description": "Open-Meteo weather forecast data",
                    "location": DEVICE_LOCATION,
                    "fields": {
                        "temperature": {
                            "unit": "°C",
                            "metric_type": "temperature",
                            "min_range": -40.0,
                            "max_range": 50.0,
                            "accuracy": 0.1
                        },
                        "humidity": {
                            "unit": "%RH",
                            "metric_type": "humidity",
                            "min_range": 0.0,
                            "max_range": 100.0,
                            "accuracy": 1.0
                        },
                        "pressure": {
                            "unit": "hPa",
                            "metric_type": "pressure",
                            "min_range": 900.0,
                            "max_range": 1100.0,
                            "accuracy": 0.1
                        },
                        "wind_speed": {
                            "unit": "km/h",
                            "metric_type": "wind_speed",
                            "min_range": 0.0,
                            "max_range": 200.0,
                            "accuracy": 0.1
                        },
                        "wind_direction": {
                            "unit": "degrees",
                            "metric_type": "wind_direction",
                            "min_range": 0.0,
                            "max_range": 360.0,
                            "accuracy": 1.0
                        },
                        "cloud_cover": {
                            "unit": "%",
                            "metric_type": "cloud_cover",
                            "min_range": 0.0,
                            "max_range": 100.0,
                            "accuracy": 1.0
                        },
                        "weather_code": {
                            "unit": "-",
                            "metric_type": "weather_code",
                            "min_range": 0.0,
                            "max_range": 99.0,
                            "accuracy": 1.0
                        }
                    }
                },
                "air_quality_ber": {
                    "type": "multi_value",
                    "description": "Open-Meteo air quality data",
                    "location": DEVICE_LOCATION,
                    "fields": {
                        "pm2_5": {
                            "unit": "µg/m³",
                            "metric_type": "pm2.5",
                            "min_range": 0.0,
                            "max_range": 500.0,
                            "accuracy": 1.0
                        },
                        "pm10": {
                            "unit": "µg/m³",
                            "metric_type": "pm10",
                            "min_range": 0.0,
                            "max_range": 500.0,
                            "accuracy": 1.0
                        },
                        "ozone": {
                            "unit": "µg/m³",
                            "metric_type": "ozone",
                            "min_range": 0.0,
                            "max_range": 500.0,
                            "accuracy": 1.0
                        },
                        "nitrogen_dioxide": {
                            "unit": "µg/m³",
                            "metric_type": "no2",
                            "min_range": 0.0,
                            "max_range": 500.0,
                            "accuracy": 1.0
                        }
                    }
                }
            }
        }

        payload = json.dumps(capabilities, indent=2)
        result = self.client.publish(topic, payload, qos=1, retain=True)
        logger.info(f"Published capabilities to {topic}")

    def _publish_status(self, status: str):
        """Publish device status"""
        topic = f"devices/{DEVICE_ID}/status"
        message = {
            "value": status,
            "timestamp": int(time.time())
        }
        payload = json.dumps(message, indent=2)
        self.client.publish(topic, payload, qos=1, retain=True)
        logger.info(f"Published status '{status}' to {topic}")

    def _publish_sensor_data(self, sensor_id: str, data: Dict[str, Any]):
        """Publish sensor data"""
        topic = f"devices/{DEVICE_ID}/sensors/{sensor_id}/data"

        # Calculate uptime
        uptime = int(time.time() - self.uptime_start)

        message = {
            "device_id": DEVICE_ID,
            "device_name": DEVICE_NAME,
            "sensor_id": sensor_id,
            "timestamp": int(time.time()),
            "type": "sensor",
            "action": "read",
            "value": data,
            "metrics": {
                "uptime": uptime
            }
        }

        payload = json.dumps(message, indent=2)
        result = self.client.publish(topic, payload, qos=0)
        logger.info(f"Published {sensor_id} data to {topic}")

    def _publish_error(self, error_message: str):
        """Publish error message"""
        topic = f"devices/{DEVICE_ID}/error"
        message = {
            "device_id": DEVICE_ID,
            "timestamp": int(time.time()),
            "value": {
                "error": error_message
            }
        }
        payload = json.dumps(message, indent=2)
        self.client.publish(topic, payload, qos=1)
        logger.error(f"Published error: {error_message}")

    def fetch_weather_data(self) -> Optional[Dict[str, Any]]:
        """Fetch current weather data from Open-Meteo API"""
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "timezone": TIMEZONE,
            "current": "temperature_2m,relative_humidity_2m,weather_code,pressure_msl,wind_speed_10m,wind_direction_10m,cloud_cover",
            "temperature_unit": "celsius",
            "wind_speed_unit": "kmh",
            "precipitation_unit": "mm"
        }

        try:
            logger.info("Fetching weather data from Open-Meteo API")
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get("error"):
                logger.error(f"API error: {data.get('reason')}")
                return None

            current = data["current"]

            # Format data in MCP Bridge format
            weather_data = {
                "temperature": {
                    "reading": current["temperature_2m"],
                    "unit": "°C",
                    "quality": 100
                },
                "humidity": {
                    "reading": current["relative_humidity_2m"],
                    "unit": "%RH",
                    "quality": 100
                },
                "pressure": {
                    "reading": current["pressure_msl"],
                    "unit": "hPa",
                    "quality": 100
                },
                "wind_speed": {
                    "reading": current["wind_speed_10m"],
                    "unit": "km/h",
                    "quality": 100
                },
                "wind_direction": {
                    "reading": current["wind_direction_10m"],
                    "unit": "degrees",
                    "quality": 100
                },
                "cloud_cover": {
                    "reading": current["cloud_cover"],
                    "unit": "%",
                    "quality": 100
                },
                "weather_code": {
                    "reading": current["weather_code"],
                    "unit": "-",
                    "quality": 100
                }
            }

            weather_desc = WEATHER_CODES.get(int(current["weather_code"]), "Unknown")
            logger.info(f"Weather: {current['temperature_2m']}°C, {current['relative_humidity_2m']}%RH, {weather_desc}")

            return weather_data

        except Exception as e:
            logger.error(f"Failed to fetch weather data: {e}")
            return None

    def fetch_air_quality_data(self) -> Optional[Dict[str, Any]]:
        """Fetch current air quality data from Open-Meteo API"""
        url = "https://air-quality-api.open-meteo.com/v1/air-quality"
        params = {
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "timezone": TIMEZONE,
            "current": "pm2_5,pm10,ozone,nitrogen_dioxide"
        }

        try:
            logger.info("Fetching air quality data from Open-Meteo API")
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get("error"):
                logger.error(f"API error: {data.get('reason')}")
                return None

            current = data["current"]

            # Format data in MCP Bridge format
            air_quality_data = {
                "pm2_5": {
                    "reading": current["pm2_5"] if current["pm2_5"] is not None else 0.0,
                    "unit": "µg/m³",
                    "quality": 100 if current["pm2_5"] is not None else 0
                },
                "pm10": {
                    "reading": current["pm10"] if current["pm10"] is not None else 0.0,
                    "unit": "µg/m³",
                    "quality": 100 if current["pm10"] is not None else 0
                },
                "ozone": {
                    "reading": current["ozone"] if current["ozone"] is not None else 0.0,
                    "unit": "µg/m³",
                    "quality": 100 if current["ozone"] is not None else 0
                },
                "nitrogen_dioxide": {
                    "reading": current["nitrogen_dioxide"] if current["nitrogen_dioxide"] is not None else 0.0,
                    "unit": "µg/m³",
                    "quality": 100 if current["nitrogen_dioxide"] is not None else 0
                }
            }

            logger.info(f"Air Quality: PM2.5={current['pm2_5']}, PM10={current['pm10']}, O3={current['ozone']}, NO2={current['nitrogen_dioxide']} µg/m³")

            return air_quality_data

        except Exception as e:
            logger.error(f"Failed to fetch air quality data: {e}")
            return None

    def update_and_publish(self):
        """Fetch data from APIs and publish via MQTT"""
        if not self.connected:
            logger.warning("Not connected to MQTT broker, skipping publish")
            return

        logger.info("=" * 60)
        logger.info(f"Update cycle at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # Fetch and publish weather data
        weather_data = self.fetch_weather_data()
        if weather_data:
            self._publish_sensor_data("weather_data_ber", weather_data)
        else:
            self._publish_error("Failed to fetch weather data")

        # Small delay between API calls
        time.sleep(1)

        # Fetch and publish air quality data
        air_quality_data = self.fetch_air_quality_data()
        if air_quality_data:
            self._publish_sensor_data("air_quality_ber", air_quality_data)
        else:
            self._publish_error("Failed to fetch air quality data")

        logger.info("Update cycle complete")

    def run(self):
        """Main loop - publishes every hour at :00 minutes"""
        logger.info("Starting Open-Meteo MQTT Device")
        logger.info(f"Location: {DEVICE_LOCATION} ({LATITUDE}, {LONGITUDE})")
        logger.info(f"Device ID: {DEVICE_ID}")
        logger.info("Will publish data every hour at :00 minutes")

        # Connect to MQTT broker
        self.connect()

        # Wait for connection
        timeout = 10
        while not self.connected and timeout > 0:
            time.sleep(1)
            timeout -= 1

        if not self.connected:
            logger.error("Failed to connect to MQTT broker")
            return

        # Do initial update immediately
        logger.info("Performing initial update...")
        self.update_and_publish()

        # Schedule hourly updates at :00 minutes
        schedule.every().hour.at(":00").do(self.update_and_publish)

        logger.info("Scheduler started - waiting for next hourly update...")

        try:
            while True:
                schedule.run_pending()
                time.sleep(30)  # Check every 30 seconds
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
        finally:
            self.disconnect()


def main():
    """Entry point"""
    device = OpenMeteoMQTTDevice()
    device.run()


if __name__ == "__main__":
    main()
