import streamlit as st
import smbus2
import bme280
import serial
from pms5003 import PMS5003
from w1thermsensor import W1ThermSensor

st.set_page_config(page_title="Sensor Dashboard", layout="wide")
st.title("Sensor Readings Dashboard")

st.markdown("This dashboard displays readings from BME280, PMS5003, and DS18B20 sensors.")

# BME280 setup
port = 1
address = 0x76 # Adafruit BME280 address. Other BME280s may be 0x76
try:
    bus = smbus2.SMBus(port)
    calibration_params = bme280.load_calibration_params(bus, address)
    bme280_available = True
except Exception as e:
    bme280_available = False
    bme_error = e

def get_bme280_data():
    if not bme280_available:
        return None
    try:
        data = bme280.sample(bus, address, calibration_params)
        return {
            "temperature": data.temperature,
            "pressure": data.pressure,
            "humidity": data.humidity
        }
    except Exception as e:
        return None

# PMS5003 setup
try:
    pms5003 = PMS5003(
        device='/dev/ttyAMA0', # Use '/dev/ttyS0' depending on raspberry pi config
        baudrate=9600,
        pin_enable=22,
        pin_reset=27
    )
    pms5003_available = True
except Exception as e:
    pms5003_available = False
    pms_error = e

def get_pms5003_data():
    if not pms5003_available:
        return None
    try:
        data = pms5003.read()
        return {
            "pm1_0": data.pm_ug_per_m3(1.0),
            "pm2_5": data.pm_ug_per_m3(2.5),
            "pm10": data.pm_ug_per_m3(10)
        }
    except Exception as e:
        return None

# DS18B20 setup
try:
    ds18b20_sensor = W1ThermSensor()
    ds18b20_available = True
except Exception as e:
    ds18b20_available = False
    ds18_error = e

def get_ds18b20_data():
    if not ds18b20_available:
        return None
    try:
        temperature = ds18b20_sensor.get_temperature()
        return {
            "temperature": temperature
        }
    except Exception as e:
        return None

# Create tabs for dedicated sections
tab1, tab2, tab3 = st.tabs(["BME280 (Environment)", "PMS5003 (Air Quality)", "DS18B20 (Temperature)"])

with tab1:
    st.header("BME280 Sensor")
    if bme280_available:
        bme_data = get_bme280_data()
        if bme_data:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Temperature", f"{bme_data['temperature']:.2f} °C")
            with col2:
                st.metric("Pressure", f"{bme_data['pressure']:.2f} hPa")
            with col3:
                st.metric("Humidity", f"{bme_data['humidity']:.2f} %")
        else:
            st.error("Error reading from BME280 sensor.")
    else:
        st.error(f"BME280 sensor not available on I2C bus. Error: {bme_error}")

with tab2:
    st.header("PMS5003 Sensor")
    if pms5003_available:
        pms_data = get_pms5003_data()
        if pms_data:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("PM 1.0", f"{pms_data['pm1_0']} µg/m³")
            with col2:
                st.metric("PM 2.5", f"{pms_data['pm2_5']} µg/m³")
            with col3:
                st.metric("PM 10", f"{pms_data['pm10']} µg/m³")
        else:
            st.error("Error reading from PMS5003 sensor.")
    else:
        st.error(f"PMS5003 sensor not available on serial port. Error: {pms_error}")

with tab3:
    st.header("DS18B20 Sensor")
    if ds18b20_available:
        ds18_data = get_ds18b20_data()
        if ds18_data:
            st.metric("Temperature", f"{ds18_data['temperature']:.2f} °C")
        else:
            st.error("Error reading from DS18B20 sensor.")
    else:
        st.error(f"DS18B20 sensor not available on 1-wire bus. Error: {ds18_error}")

