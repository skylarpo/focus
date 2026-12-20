"""同時監測空氣與姿勢，使用同一條 MQTT 連線。"""
import time
from machine import Pin
import posture_v2 as posture
import scd41_led
import air_mqtt


def main():
    trig = Pin(posture.TRIG_PIN, Pin.OUT, value=0)
    echo = Pin(posture.ECHO_PIN, Pin.IN)
    start = None
    alerted = False
    topic = b"D1546688/aita/esp32/focus_guard/posture"

    def sample_posture():
        nonlocal start, alerted
        try:
            distance = posture.read_distance(trig, echo)
        except (OSError, ValueError):
            distance = None
        start, state = posture.check_posture(distance, start, time.ticks_ms())
        if state == "未靠近":
            alerted = False
        elif state == "疑似趴睡" and not alerted:
            posture.play_alert()
            alerted = True
        air_mqtt.publish(topic, {"distance_cm": round(distance, 1)
                                 if distance is not None else None,
                                 "status": state})

    try:
        scd41_led.main(air_mqtt.publish_reading, sample_posture)
    finally:
        trig.value(0)
        air_mqtt.close_client()


if __name__ == "__main__":
    main()
