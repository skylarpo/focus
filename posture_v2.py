"""FocusGuard 趴睡提醒單檔測試。5V ECHO 必須先分壓再接 GPIO26。"""
import time

TRIG_PIN = 25
ECHO_PIN = 26
NEAR_CM = 30  # 暫定值，感測器從桌面前方朝向使用者
HOLD_MS = 5000


BUZZER_PIN = 27
# 每一組是（頻率 Hz，播放時間 ms），依序為 Do、Mi、Sol。
NOTES = [(523, 150), (659, 150), (784, 300)]


def play_alert():
    """播放一次上行提示音，中途停止也會關閉 PWM。"""
    from machine import Pin, PWM
    buzzer = PWM(Pin(BUZZER_PIN), freq=523, duty_u16=0)
    try:
        for freq, duration in NOTES:
            buzzer.freq(freq)
            buzzer.duty_u16(32768)
            time.sleep_ms(duration)
            buzzer.duty_u16(0)
            time.sleep_ms(60)
    finally:
        buzzer.duty_u16(0)
        buzzer.deinit()
        Pin(BUZZER_PIN, Pin.OUT, value=0)


def read_distance(trig, echo):
    """送出觸發脈波，將聲波往返時間換算成公分。"""
    from machine import time_pulse_us
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)
    duration = time_pulse_us(echo, 1, 30000)
    if duration <= 0:
        raise OSError("回波逾時")
    distance = duration * 0.0343 / 2
    if distance < 2 or distance > 400:
        raise ValueError("超出量測範圍")
    return distance


def check_posture(distance, start, now):
    """連續靠近才提醒，離開或失去回波就重新計時。"""
    if distance is None:
        return None, "無法判斷"
    if distance >= NEAR_CM:
        return None, "未靠近"
    if start is None:
        start = now
    if time.ticks_diff(now, start) >= HOLD_MS:
        return start, "疑似趴睡"
    return start, "靠近中"


def main():
    """每半秒量測一次，按 Ctrl+C 停止。"""
    from machine import Pin
    trig = Pin(TRIG_PIN, Pin.OUT, value=0)
    echo = Pin(ECHO_PIN, Pin.IN)
    start = None
    alerted = False
    print("單檔版 V2｜開始測距，請依序測試坐正、趴下、坐正")
    try:
        while True:
            try:
                distance = read_distance(trig, echo)
            except (OSError, ValueError) as error:
                distance = None
                print("測距失敗", error)
            start, state = check_posture(distance, start, time.ticks_ms())
            if distance is None:
                print(state, "，稍後重試")
            else:
                print(f"距離 {distance:.1f} cm | {state}")
            # 同一次靠近只響一次，確認離開才恢復提醒。
            if state == "未靠近":
                alerted = False
            elif state == "疑似趴睡" and not alerted:
                play_alert()
                alerted = True
            time.sleep_ms(500)
    except KeyboardInterrupt:
        print("停止測距")
    finally:
        trig.value(0)


if __name__ == "__main__":
    main()
