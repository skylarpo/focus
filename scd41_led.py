"""FocusGuard：在 Thonny 直接執行，依 CO₂ 濃度改變 RGB 燈色。"""
import time

SCD41_ADDR = 0x62
SDA_PIN = 19
SCL_PIN = 18
RED_PIN = 32
GREEN_PIN = 33
BLUE_PIN = 13
COMMON_ANODE = False  # 共用腳接 GND 用 False，接 3.3V 用 True

colors = {
    "紅": (255, 0, 0),
    "綠": (0, 255, 0),
    "藍": (0, 0, 255),
    "黃": (255, 180, 0),
    "橘": (255, 45, 0)
}


def set_color(red, green, blue):
    """將 0～255 的亮度換成 0～65535 的 PWM 數值。"""
    if COMMON_ANODE:
        red = 255 - red
        green = 255 - green
        blue = 255 - blue
    r.duty_u16(red * 257)
    g.duty_u16(green * 257)
    b.duty_u16(blue * 257)


def co2_color(co2):
    """依專題設定的 ppm 門檻回傳顏色名稱。"""
    if co2 <= 0:
        raise ValueError("CO2 讀值無效")
    elif co2 < 800:
        return "綠"
    elif co2 < 1000:
        return "黃"
    elif co2 < 1500:
        return "橘"
    else:
        return "紅"


def send_cmd(cmd, delay_ms=2):
    """先傳送指令的高位元組，再傳送低位元組。"""
    i2c.writeto(SCD41_ADDR, bytes([cmd >> 8, cmd & 0xFF]))
    time.sleep_ms(delay_ms)


def crc8(data):
    """計算校驗值，檢查傳輸資料有沒有出錯。"""
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = (crc << 1) ^ 0x31
            else:
                crc <<= 1
            crc &= 0xFF
    return crc


def read_words(count):
    """每組含兩個資料位元組與一個校驗位元組。"""
    data = i2c.readfrom(SCD41_ADDR, count * 3)
    if len(data) != count * 3:
        raise OSError("資料長度不足")
    words = []
    for i in range(0, len(data), 3):
        if crc8(data[i:i + 2]) != data[i + 2]:
            raise OSError("CRC 校驗失敗")
        words.append(data[i] * 256 + data[i + 1])
    return words


def data_ready():
    """狀態值的低 11 位只要有一位為 1，就有新資料。"""
    send_cmd(0xE4B8)
    status = read_words(1)[0]
    return (status & 0x07FF) != 0


def read_measurement():
    """回傳 CO₂ 濃度、攝氏溫度、相對濕度。"""
    send_cmd(0xEC05)
    co2, t_raw, rh_raw = read_words(3)
    temp = -45 + 175 * t_raw / 65535
    rh = 100 * rh_raw / 65535
    return co2, temp, rh


def monitor(on_reading=None, on_tick=None):
    """每秒檢查一次，約每五秒更新一次燈號。"""
    last = time.ticks_ms()
    while True:
        if on_tick is not None:
            on_tick()
        time.sleep_ms(500 if on_tick else 1000)
        if data_ready():
            co2, temp, rh = read_measurement()
            name = co2_color(co2)
            red, green, blue = colors[name]
            set_color(red, green, blue)
            print(f"CO2: {co2} ppm | 溫度: {temp:.1f} C | 濕度: {rh:.1f}% | {name}燈")
            if on_reading:
                on_reading(co2, temp, rh, name)
            last = time.ticks_ms()
        elif time.ticks_diff(time.ticks_ms(), last) >= 15000:
            raise OSError("15 秒未收到新資料")


def main(on_reading=None, on_tick=None):
    """初始化硬體、測試燈色，感測異常時亮藍燈並重試。"""
    from machine import Pin, PWM, I2C
    global r, g, b, i2c
    r = PWM(Pin(RED_PIN), freq=1000)
    g = PWM(Pin(GREEN_PIN), freq=1000)
    b = PWM(Pin(BLUE_PIN), freq=1000)
    measuring = False
    try:
        for name in ["紅", "綠", "藍", "黃", "橘"]:
            print("測試燈色", name)
            red, green, blue = colors[name]
            set_color(red, green, blue)
            time.sleep_ms(800)
        set_color(0, 0, 0)

        while True:
            try:
                i2c = I2C(0, sda=Pin(SDA_PIN), scl=Pin(SCL_PIN), freq=100000)
                if SCD41_ADDR not in i2c.scan():
                    raise OSError("找不到 0x62，請檢查 SDA19、SCL18 與供電")
                send_cmd(0x3F86, 500)  # 停止上一次量測
                send_cmd(0x21B1)       # 開始週期量測
                measuring = True
                print("開始量測，請等候約 5 秒")
                monitor(on_reading, on_tick)
            except (OSError, ValueError) as e:
                set_color(0, 0, 255)
                print("讀取錯誤，3 秒後重試", e)
                time.sleep(3)
    except KeyboardInterrupt:
        print("停止量測")
    finally:
        set_color(0, 0, 0)
        for led in (r, g, b):
            led.deinit()
        for pin in (RED_PIN, GREEN_PIN, BLUE_PIN):
            Pin(pin, Pin.OUT, value=int(COMMON_ANODE))
        if measuring:
            try:
                send_cmd(0x3F86, 500)
            except OSError:
                print("未能送出停止指令")


if __name__ == "__main__":
    main()
