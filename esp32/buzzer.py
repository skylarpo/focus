"""FocusGuard 無源蜂鳴器，直接執行可試聽一次。"""
import time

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


def main():
    """單獨測試蜂鳴器。"""
    print("開始播放 Do、Mi、Sol")
    play_alert()
    print("播放完成")


if __name__ == "__main__":
    main()
