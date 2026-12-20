"""FocusGuard SCD41。可直接在 Thonny 執行，也可 import SCD41。"""

import time

ADDRESS = 0x62
START = b'\x21\xb1'
STOP = b'\x3f\x86'
READY = b'\xe4\xb8'
READ = b'\xec\x05'


def crc8(data):
    """計算 Sensirion 每兩個資料位元組的校驗值。"""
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


def decode_words(data, count):
    """驗證每組的長度與 CRC，回傳 16 位元整數串列。"""
    if len(data) != count * 3:
        raise ValueError("Incomplete SCD41 response")
    words = []
    for i in range(0, len(data), 3):
        if crc8(data[i:i + 2]) != data[i + 2]:
            raise ValueError("SCD41 CRC mismatch")
        words.append(data[i] * 256 + data[i + 1])
    return words


class SCD41:
    def __init__(self, i2c):
        self.bus = i2c

    def stop(self):
        """停止週期量測，等待感測器回到待機狀態。"""
        self.bus.writeto(ADDRESS, STOP)
        time.sleep_ms(500)

    def start(self):
        """先停止上一次程式留下的量測，再啟動每五秒量測。"""
        self.stop()
        self.bus.writeto(ADDRESS, START)

    def _query(self, command, count):
        """發送指令後等待感測器準備回應。"""
        self.bus.writeto(ADDRESS, command)
        time.sleep_ms(2)
        return decode_words(self.bus.readfrom(ADDRESS, 3 * count), count)

    def read(self):
        """無新資料時回傳 None，否則回傳可直接轉成 JSON 的字典。"""
        status = self._query(READY, 1)[0]
        if (status & 0x07FF) == 0:
            return None
        co2, temp, humidity = self._query(READ, 3)
        if co2 == 0:
            raise ValueError("Invalid CO2 reading")
        return {
            "co2_ppm": co2,
            "temperature_c": round(-45 + 175 * temp / 65535, 1),
            "humidity_pct": round(100 * humidity / 65535, 1),
        }


def main():
    """獨立測試。接線或讀取異常時顯示原因並重新連線。"""
    from machine import I2C, Pin

    sensor = None
    try:
        while True:
            try:
                bus = I2C(0, sda=Pin(19), scl=Pin(18), freq=100000)
                addresses = bus.scan()
                print("I2C:", [hex(addr) for addr in addresses])
                if ADDRESS not in addresses:
                    raise OSError("0x62 not found. Check SDA21, SCL22, GND and power.")
                sensor = SCD41(bus)
                sensor.start()
                print("SCD41 started. First reading in about 5 seconds.")
                last = time.ticks_ms()
                while True:
                    time.sleep_ms(500)
                    data = sensor.read()
                    if data is not None:
                        last = time.ticks_ms()
                        print("CO2: {} ppm | Temp: {:.1f} C | RH: {:.1f}%".format(
                            data["co2_ppm"], data["temperature_c"], data["humidity_pct"]))
                    elif time.ticks_diff(time.ticks_ms(), last) > 15000:
                        raise OSError("No new reading for 15 seconds")
            except (OSError, ValueError) as error:
                print("SCD41:", error, "Retry in 3 seconds.")
                time.sleep_ms(3000)
    except KeyboardInterrupt:
        print("Test stopped.")
    finally:
        if sensor is not None:
            try:
                sensor.stop()
            except OSError:
                print("Could not stop sensor. Check wiring.")


if __name__ == "__main__":
    main()

