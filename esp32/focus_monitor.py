"""同時監測空氣與姿勢，使用同一條 MQTT 連線。"""
import time
from machine import Pin, PWM
import pomodoro
import posture_v2 as posture
import scd41_led
import air_mqtt


paused = False


def timer_command(topic, payload):
    global paused
    if topic == air_mqtt.COMMAND:
        print("收到番茄鐘指令", payload)
        if payload in (b"pause", b"resume"):
            paused = payload == b"pause"


def timer_updates():
    focus, short, long_break = pomodoro.durations(pomodoro.TEST_MODE)
    while True:
        for number in range(1, 5):
            rest = ("長休息", long_break) if number == 4 else ("短休息", short)
            for phase, seconds in (("專注", focus), rest):
                last = time.ticks_ms()
                remaining_ms = seconds * 1000
                was_paused = paused
                previous = None
                while True:
                    now = time.ticks_ms()
                    if not was_paused:
                        remaining_ms -= time.ticks_diff(now, last)
                    last = now
                    was_paused = paused
                    left = (remaining_ms + 999) // 1000
                    if left <= 0:
                        break
                    display = phase + "（暫停）" if paused else phase
                    if (left, display) != previous or paused:
                        air_mqtt.publish(b"D1546688/aita/esp32/focus_guard/timer", {
                            "round": number, "phase": display,
                            "remaining": "{:02d}:{:02d}".format(left // 60, left % 60)})
                        previous = (left, display)
                    yield
                buzzer = PWM(Pin(pomodoro.BUZZER_PIN), freq=523, duty_u16=0)
                try:
                    notes = pomodoro.UP if phase == "專注" else pomodoro.DOWN
                    pomodoro.play_notes(buzzer, notes)
                finally:
                    buzzer.deinit()
                    Pin(pomodoro.BUZZER_PIN, Pin.OUT, value=0)


def main():
    trig = Pin(posture.TRIG_PIN, Pin.OUT, value=0)
    echo = Pin(posture.ECHO_PIN, Pin.IN)
    start = None
    alerted = False
    air_mqtt.command_handler = timer_command
    timer = timer_updates()
    topic = b"D1546688/aita/esp32/focus_guard/posture"

    def sample_posture():
        nonlocal start, alerted
        next(timer)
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
        air_mqtt.command_handler = None
        trig.value(0)
        air_mqtt.close_client()


if __name__ == "__main__":
    main()
