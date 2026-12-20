"""FocusGuard 網路測試。請先把 wifi_config.py 存入 ESP32 根目錄。"""
import sys
import time
import os
import binascii

BROKER = "mqtt.clearsky.idv.tw"
PORT = 8883
received = False
topic = b"D1546688/aita/esp32/focus_guard"
payload = b""


def wifi_connect(ssid, password):
    """等待取得 IP，最多嘗試兩次。"""
    import network
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    for attempt in range(1, 3):
        if not wifi.isconnected():
            print("連線 Wi-Fi，第", attempt, "次")
            try:
                wifi.connect(ssid, password)
            except OSError as error:
                print("無法開始連線", error)
        for i in range(30):
            if wifi.isconnected():
                print("Wi-Fi 已連線，IP", wifi.ifconfig()[0])
                return wifi
            time.sleep_ms(500)
        wifi.disconnect()
    raise OSError("請檢查 2.4 GHz Wi-Fi 名稱和密碼")


def on_message(name, message):
    """比對指定的主題和內容。"""
    global received
    print("收到訊息", name, message[:80])
    if name == topic and message == payload:
        received = True


def mqtt_connect(client):
    """先訂閱再發送，確認訊息能來回傳遞。"""
    global received
    client.set_callback(on_message)
    client.connect()
    print("MQTT 已連線", BROKER)
    if hasattr(client.sock, "settimeout"):
        client.sock.settimeout(10)
    print("正在訂閱", topic.decode())
    client.subscribe(topic)
    print("收到訂閱回覆 SUBACK")
    received = False
    print("正在發布", payload.decode())
    client.publish(topic, payload, qos=1)
    print("收到發布確認 PUBACK")
    if received:
        print("MQTT 收發成功", payload.decode())
        return True
    for i in range(100):
        client.check_msg()
        if received:
            print("MQTT 收發成功", payload.decode())
            return True
        time.sleep_ms(100)
    print("已收到發布確認，但未收到相符回傳。請對照 MQTT Explorer 的測試編號。")
    return False


def main():
    """只在登入時使用帳密，測試訊息不含感測值。"""
    global payload
    try:
        from wifi_config import WIFI_SSID, WIFI_PASSWORD, MQTT_USER, MQTT_PASSWORD
    except ImportError:
        print("請確認 ESP32 根目錄的 wifi_config.py 有 Wi-Fi 和 MQTT 帳密")
        return
    if not MQTT_USER or not MQTT_PASSWORD:
        print("請在 wifi_config.py 填入 MQTT_USER 和 MQTT_PASSWORD")
        return
    if not WIFI_SSID:
        print("請在 wifi_config.py 填入 Wi-Fi 名稱和密碼")
        return
    try:
        wifi_connect(WIFI_SSID, WIFI_PASSWORD)
    except OSError as error:
        print("Wi-Fi 失敗", error)
        return
    try:
        from umqtt.simple import MQTTClient
    except ImportError:
        print("缺少 umqtt.simple，請在 Thonny 套件管理員安裝 micropython-umqtt.simple")
        return
    for attempt in range(1, 3):
        token = binascii.hexlify(os.urandom(6))
        payload = b"Hello FocusGuard " + token
        client = None
        try:
            print("測試 MQTT，第", attempt, "次")
            print("連線主機", BROKER, PORT, "TLS")
            # 測試模式僅加密，未驗證伺服器憑證。
            client = MQTTClient(
                b"fg-" + token, BROKER, port=PORT,
                user=MQTT_USER.encode(), password=MQTT_PASSWORD.encode(),
                keepalive=30, ssl=True, ssl_params={"server_hostname": BROKER}
            )
            if mqtt_connect(client):
                return
        except Exception as error:
            print("MQTT 連線或收發失敗", repr(error))
            if hasattr(sys, "print_exception"):
                sys.print_exception(error)
        finally:
            if getattr(client, "sock", None) is not None:
                try:
                    client.disconnect()
                except OSError:
                    client.sock.close()
        time.sleep(1)
    print("測試結束，請查看最後完成的步驟")


if __name__ == "__main__":
    main()
