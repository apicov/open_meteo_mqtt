# Open-Meteo MQTT Device Simulator

A Python script that acts as a virtual IoT device, fetching weather and air quality data from Open-Meteo API and publishing it via MQTT in the same format as the ESP32 sensor hub.

## Features

- **Two virtual sensors:**
  - `weather_data`: Temperature, humidity, pressure, wind speed/direction, cloud cover, weather code
  - `air_quality`: PM2.5, PM10, Ozone (O₃), Nitrogen Dioxide (NO₂)

- **MQTT Protocol:** Uses the same ESP32 MCP Bridge protocol
- **Hourly Updates:** Fetches and publishes data every hour at :00 minutes
- **Auto-discovery:** Publishes device capabilities on startup
- **Error Handling:** Publishes error messages if API calls fail

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install requests paho-mqtt schedule
```

## Configuration

Edit the configuration section at the top of `open_meteo_mqtt_device.py`:

```python
# Device Configuration
DEVICE_ID = "open_meteo_berlin"
DEVICE_NAME = "open_meteo_berlin"
DEVICE_LOCATION = "Berlin, Germany"

# MQTT Configuration
MQTT_BROKER = "localhost"  # Change to your MQTT broker IP/hostname
MQTT_PORT = 1883
MQTT_USERNAME = None  # Set if authentication required
MQTT_PASSWORD = None  # Set if authentication required

# Open-Meteo API Configuration
LATITUDE = 52.527413
LONGITUDE = 13.299264
TIMEZONE = "Europe/Berlin"
```

## Usage

Run the script:
```bash
python open_meteo_mqtt_device.py
```

Or make it executable and run:
```bash
chmod +x open_meteo_mqtt_device.py
./open_meteo_mqtt_device.py
```

The script will:
1. Connect to the MQTT broker
2. Publish device capabilities (retained message)
3. Perform an initial data fetch and publish
4. Schedule hourly updates at :00 minutes past each hour

## MQTT Topics

The device publishes to the following topics:

- `devices/{device_id}/capabilities` - Device capabilities (retained)
- `devices/{device_id}/sensors/weather_data/data` - Weather sensor readings
- `devices/{device_id}/sensors/air_quality/data` - Air quality sensor readings
- `devices/{device_id}/status` - Device status (online/offline)
- `devices/{device_id}/error` - Error messages

## Message Format

### Weather Data Example
```json
{
  "device_id": "open_meteo_berlin",
  "device_name": "open_meteo_berlin",
  "sensor_id": "weather_data",
  "timestamp": 1699872000,
  "type": "sensor",
  "action": "read",
  "value": {
    "temperature": {
      "reading": 12.5,
      "unit": "°C",
      "quality": 100
    },
    "humidity": {
      "reading": 75.0,
      "unit": "%RH",
      "quality": 100
    },
    "pressure": {
      "reading": 1013.2,
      "unit": "hPa",
      "quality": 100
    },
    "wind_speed": {
      "reading": 15.3,
      "unit": "km/h",
      "quality": 100
    },
    "wind_direction": {
      "reading": 245.0,
      "unit": "degrees",
      "quality": 100
    },
    "cloud_cover": {
      "reading": 50.0,
      "unit": "%",
      "quality": 100
    },
    "weather_code": {
      "reading": 2.0,
      "unit": "code",
      "quality": 100
    }
  },
  "metrics": {
    "uptime": 3600
  }
}
```

### Air Quality Data Example
```json
{
  "device_id": "open_meteo_berlin",
  "device_name": "open_meteo_berlin",
  "sensor_id": "air_quality",
  "timestamp": 1699872001,
  "type": "sensor",
  "action": "read",
  "value": {
    "pm2_5": {
      "reading": 12.5,
      "unit": "µg/m³",
      "quality": 100
    },
    "pm10": {
      "reading": 18.3,
      "unit": "µg/m³",
      "quality": 100
    },
    "ozone": {
      "reading": 45.2,
      "unit": "µg/m³",
      "quality": 100
    },
    "nitrogen_dioxide": {
      "reading": 22.1,
      "unit": "µg/m³",
      "quality": 100
    }
  },
  "metrics": {
    "uptime": 3601
  }
}
```

## Running as a Service (Linux)

To run the script as a systemd service:

1. Create service file `/etc/systemd/system/open-meteo-mqtt.service`:
```ini
[Unit]
Description=Open-Meteo MQTT Device
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/esp32-c6_MCP_sensor_hub
ExecStart=/usr/bin/python3 /path/to/esp32-c6_MCP_sensor_hub/open_meteo_mqtt_device.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

2. Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable open-meteo-mqtt
sudo systemctl start open-meteo-mqtt
```

3. Check status:
```bash
sudo systemctl status open-meteo-mqtt
```

## API Rate Limits

Open-Meteo API free tier limits:
- 10,000 API calls per day
- 5,000 API calls per hour
- 600 API calls per minute

This script makes 2 API calls per hour (weather + air quality), totaling 48 calls per day, well within the free tier limits.

## Integration with ESP32 MCP Bridge

This Python device uses the same MQTT message format as the ESP32 sensor hub, so it can be used alongside physical ESP32 devices. Your MQTT subscriber or MCP server will see it as just another device.

## Testing

To test MQTT messages, you can use `mosquitto_sub`:

```bash
# Subscribe to all topics from this device
mosquitto_sub -h localhost -t "devices/open_meteo_berlin/#" -v

# Subscribe to weather data only
mosquitto_sub -h localhost -t "devices/open_meteo_berlin/sensors/weather_data/data" -v

# Subscribe to air quality data only
mosquitto_sub -h localhost -t "devices/open_meteo_berlin/sensors/air_quality/data" -v
```

## Troubleshooting

- **Connection refused**: Check MQTT broker address and port
- **Authentication error**: Verify MQTT_USERNAME and MQTT_PASSWORD
- **No data published**: Check logs for API errors
- **Rate limit errors**: Reduce update frequency if hitting API limits

## License

This script follows the same license as the ESP32 MCP Sensor Hub project.
