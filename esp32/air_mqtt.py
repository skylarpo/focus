"""以本機 MQTT 傳送 SCD41 的量測值與通風提醒。"""
import json
import time
import binascii
from machine import unique_id
from umqtt.simple import MQTTClient
import network
import scd41_led
from local_mqtt_config import BROKER, MQTT_USER, MQTT_PASSWORD
from wifi_config import WIFI_SSID, WIFI_PASSWORD

TOPIC = b"D1546688/aita/esp32/focus_guard/air"
COMMAND = b"D1546688/aita/esp32/focus_guard/timer/set"
command_handler = None
wifi = network.WLAN(network.STA_IF)
client = None
retry_at = time.ticks_ms()


def publish_reading(co2, temp, rh, color):
    status = "需要通風" if co2 >= 1000 else "正常"
    print("通風狀態", status)
    reading = {"co2_ppm": co2, "temperature_c": round(temp, 1),
               "humidity_pct": round(rh, 1), "led": color, "status": status}
    publish(TOPIC, reading)


def publish(topic, reading):
    global client, retry_at
    if time.ticks_diff(time.ticks_ms(), retry_at) < 0 and client is None:
        return
    try:
        if not wifi.isconnected():
            close_client()
            wifi.active(True)
            wifi.connect(WIFI_SSID, WIFI_PASSWORD)
            retry_at = time.ticks_add(time.ticks_ms(), 10000)
            return
        if client is None:
            client = MQTTClient(b"air-" + binascii.hexlify(unique_id()), BROKER,
                                port=1883, user=MQTT_USER.encode(),
                                password=MQTT_PASSWORD.encode(), keepalive=30)
            if command_handler:
                client.set_callback(command_handler)
            client.connect()
            if command_handler:
                client.subscribe(COMMAND)
                print("已訂閱番茄鐘控制", COMMAND)
        if command_handler:
            client.check_msg()
        client.publish(topic, json.dumps(reading).encode())
    except OSError as error:
        close_client()
        retry_at = time.ticks_add(time.ticks_ms(), 10000)
        print("網路傳送失敗，稍後重試", error)


def close_client():
    global client
    if client is not None and getattr(client, "sock", None):
        client.sock.close()
    client = None


if __name__ == "__main__":
    retry_at = time.ticks_ms()
    try:
        scd41_led.main(publish_reading)
    finally:
        close_client()
