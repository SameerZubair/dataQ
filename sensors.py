import time
import random

# Hardware Imports (Wrapped in try-except for mocking)
try:
    import board
    from adafruit_bme280 import basic as adafruit_bme280
    bme280_available = True
    try:
        i2c = board.I2C()
        bme280 = adafruit_bme280.Adafruit_BME280_I2C(i2c)
    except Exception as e:
        print(f"BME280 Init Error: {e}")
        bme280_available = False
except (ImportError, NotImplementedError) as e:
    print(f"Adafruit BME280 library issue or missing board: {e}. Using mock.")
    bme280_available = False

try:
    from pms5003 import PMS5003
    pms5003_available = True
    try:
        pms5003_sensor = PMS5003()
    except Exception as e:
        print(f"PMS5003 Init Error: {e}")
        pms5003_available = False
except ImportError:
    print("PMS5003 library not found, using mock.")
    pms5003_available = False

try:
    from w1thermsensor import W1ThermSensor, Sensor
    ds18b20_available = True
    try:
        ds18b20_sensor = W1ThermSensor(Sensor.DS18B20)
    except Exception as e:
        print(f"DS18B20 Init Error: {e}")
        ds18b20_available = False
except ImportError:
    print("w1thermsensor library not found, using mock.")
    ds18b20_available = False


def get_bme280():
    """Reads data from the BME280 sensor, falling back to mock data if unavailable."""
    if bme280_available:
        try:
            return {
                "temperature": round(bme280.temperature, 2),
                "humidity": round(bme280.relative_humidity, 2),
                "pressure": round(bme280.pressure, 2)
            }
        except Exception as e:
            print(f"BME280 Read Error: {e}")
            pass
    # Mock Data
    return {
        "temperature": round(random.uniform(20.0, 30.0), 2),
        "humidity": round(random.uniform(40.0, 60.0), 2),
        "pressure": round(random.uniform(1000.0, 1020.0), 2)
    }

def get_pms5003():
    """Reads data from the PMS5003 sensor, falling back to mock data if unavailable."""
    if pms5003_available:
        try:
            readings = pms5003_sensor.read()
            return {
                "pm1_0": readings.pm_ug_per_m3(1.0),
                "pm2_5": readings.pm_ug_per_m3(2.5),
                "pm10": readings.pm_ug_per_m3(10)
            }
        except Exception as e:
            print(f"PMS5003 Read Error: {e}")
            pass
    # Mock Data
    return {
        "pm1_0": round(random.uniform(1.0, 10.0), 1),
        "pm2_5": round(random.uniform(5.0, 25.0), 1),
        "pm10": round(random.uniform(10.0, 50.0), 1)
    }

def get_ds18b20():
    """Reads data from the DS18B20 sensor, falling back to mock data if unavailable."""
    if ds18b20_available:
        try:
            return {
                "temperature": round(ds18b20_sensor.get_temperature(), 2)
            }
        except Exception as e:
            print(f"DS18B20 Read Error: {e}")
            pass
    # Mock Data
    return {
        "temperature": round(random.uniform(15.0, 25.0), 2)
    }
