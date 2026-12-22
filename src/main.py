"""FocusGuard 電腦端，接收空氣資料或查詢每日統計。"""
import json
import sys
from pathlib import Path
import paho.mqtt.client as mqtt
from storage import DATA, find_files, read_co2, save_reading

TOPIC = "D1546688/aita/esp32/focus_guard/air"
ROOT = Path(__file__).resolve().parents[1]


def on_connect(client, userdata, flags, reason_code, properties):
    """每次連線成功後重新訂閱空氣資料。"""
    if reason_code.is_failure:
        print("連線被拒絕", reason_code)
        client.disconnect()
        return
    client.subscribe(TOPIC, qos=0)
    print("已連線，等待感測資料。按 Ctrl+C 回選單。")


def on_message(client, userdata, message):
    """只儲存有效的新訊息。"""
    if message.retain:
        return
    try:
        data = json.loads(message.payload)
        co2 = save_reading(data)
        if co2 >= 1000:
            state = "需要通風"
        elif co2 >= 800:
            state = "注意"
        else:
            state = "正常"
        print(f"已儲存 CO₂ {co2} ppm，{state}")
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError, OSError) as error:
        print("未儲存這筆資料", error)


def receive():
    """讀取本機設定並持續接收，沒有設定時仍能查歷史資料。"""
    try:
        sys.path.append(str(ROOT))
        from local_mqtt_config import BROKER, MQTT_USER, MQTT_PASSWORD
        if not all(isinstance(x, str) and x.strip() for x in (BROKER, MQTT_USER, MQTT_PASSWORD)):
            print("請填寫本機 MQTT 設定")
            return
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
        client.on_connect = on_connect
        client.on_message = on_message
        client.connect_timeout = 5
        try:
            client.connect(BROKER, 1883, 30)
            client.loop_forever()
        finally:
            client.disconnect()
    except KeyboardInterrupt:
        print("停止接收")
    except (ImportError, SyntaxError, NameError, OSError, ValueError, mqtt.MQTTException) as error:
        print("請檢查 local_mqtt_config.py 和 Broker", error)


def statistics(values):
    """回傳筆數、平均、最低、最高濃度，沒有資料時回傳空字典。"""
    if not values:
        return {}
    return {"count": len(values), "average": sum(values) / len(values),
            "low": min(values), "high": max(values)}


def show_daily():
    """每個日期顯示一行 CO₂ 統計。"""
    found = False
    for path in find_files(DATA):
        result = statistics(read_co2(path))
        if result:
            found = True
            print(f"{path.stem} 共 {result['count']} 筆，平均 {result['average']:.1f} ppm，"
                  f"最低 {result['low']} ppm，最高 {result['high']} ppm")
    if not found:
        print("尚無有效紀錄")


def main():
    """驗證選單輸入。"""
    while True:
        try:
            choice = input("1 接收 MQTT　2 每日 CO₂ 統計　0 離開 > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if choice == "1":
            receive()
        elif choice == "2":
            show_daily()
        elif choice == "0":
            break
        else:
            print("請輸入 0、1 或 2")


if __name__ == "__main__":
    main()
