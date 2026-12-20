"""FocusGuard 自動番茄鐘，按 F5 開始，Ctrl+C 停止。"""
import time

TEST_MODE = True  # 正式使用改成 False
BUZZER_PIN = 27
UP = [523, 659, 784]
DOWN = [784, 659, 523]


def durations(test_mode):
    """回傳專注、短休息、長休息的秒數。"""
    if test_mode:
        return 15, 5, 10
    return 25 * 60, 5 * 60, 15 * 60


def play_notes(buzzer, notes):
    """播放三個短音。"""
    for freq in notes:
        buzzer.freq(freq)
        buzzer.duty_u16(32768)
        time.sleep_ms(150)
        buzzer.duty_u16(0)
        time.sleep_ms(50)


def countdown(number, phase, seconds, start):
    """使用經過時間倒數，上升提示音算入休息時間。"""
    previous = -1
    while True:
        elapsed = time.ticks_diff(time.ticks_ms(), start)
        left = seconds - elapsed // 1000
        if left <= 0:
            return
        if left != previous:
            print("第{}輪 {} 剩餘 {:02d}:{:02d}".format(number, phase, left // 60, left % 60))
            previous = left
        time.sleep_ms(50)


def run_cycle(buzzer):
    """每四輪安排一次長休息。"""
    focus, short, long_break = durations(TEST_MODE)
    for number in range(1, 5):
        countdown(number, "專注", focus, time.ticks_ms())
        start = time.ticks_ms()
        play_notes(buzzer, UP)
        if number == 4:
            countdown(number, "長休息", long_break, start)
        else:
            countdown(number, "短休息", short, start)
        play_notes(buzzer, DOWN)


def main():
    """自動循環，停止時關閉蜂鳴器。"""
    from machine import Pin, PWM
    buzzer = PWM(Pin(BUZZER_PIN), freq=523, duty_u16=0)
    try:
        if TEST_MODE:
            print("番茄鐘測試模式")
        else:
            print("番茄鐘正式模式")
        while True:
            run_cycle(buzzer)
    except KeyboardInterrupt:
        print("番茄鐘已停止")
    finally:
        buzzer.duty_u16(0)
        buzzer.deinit()
        Pin(BUZZER_PIN, Pin.OUT, value=0)


if __name__ == "__main__":
    main()
