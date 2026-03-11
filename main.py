import streamlit as st
import time
from sensors import get_bme280, get_pms5003, get_ds18b20

# Streamlit page configuration
st.set_page_config(page_title="Sensor Dashboard", page_icon="🌡️", layout="wide")

st.title("🌡️ Environmental Sensor Dashboard")
st.markdown("Real-time readings from BME280, PMS5003, and DS18B20 sensors.")

# Dedicated sections for each sensor
st.header("BME280: Temperature, Humidity, Pressure")
bme280_col1, bme280_col2, bme280_col3 = st.columns(3)

st.header("PMS5003: Particulate Matter")
pms_col1, pms_col2, pms_col3 = st.columns(3)

st.header("DS18B20: Probe Temperature")
ds18b20_col1, = st.columns(1)

# Fetch readings once per rerun
try:
    bme_data = get_bme280()
    pms_data = get_pms5003()
    ds_data = get_ds18b20()

    # Update BME280 metrics
    bme280_col1.metric(label="Temperature", value=f"{bme_data['temperature']} °C")
    bme280_col2.metric(label="Humidity", value=f"{bme_data['humidity']} %")
    bme280_col3.metric(label="Pressure", value=f"{bme_data['pressure']} hPa")

    # Update PMS5003 metrics
    pms_col1.metric(label="PM 1.0", value=f"{pms_data['pm1_0']} µg/m³")
    pms_col2.metric(label="PM 2.5", value=f"{pms_data['pm2_5']} µg/m³")
    pms_col3.metric(label="PM 10", value=f"{pms_data['pm10']} µg/m³")

    # Update DS18B20 metrics
    ds18b20_col1.metric(label="Probe Temperature", value=f"{ds_data['temperature']} °C")

except Exception as e:
    st.error(f"An error occurred: {e}")

st.write("---")
st.write("Auto-refreshing every 2 seconds...")

if st.button("Refresh Readings Now"):
    st.rerun()

# Rerun the script automatically after 2 seconds
time.sleep(2)
st.rerun()