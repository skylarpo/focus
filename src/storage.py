"""處理空氣感測資料與每日 CSV。"""
import csv
import math
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
FIELDS = ["time", "co2_ppm", "temperature_c", "humidity_pct"]


def check_reading(data):
    """檢查一筆 MQTT 或 CSV 資料，回傳有效的三個數值。"""
    values = []
    for key in FIELDS[1:]:
        if isinstance(data[key], bool):
            raise ValueError("不可使用布林值")
        value = float(data[key])
        if not math.isfinite(value):
            raise ValueError("數值異常")
        values.append(value)
    co2, temp, rh = values
    if not co2.is_integer() or not 0 < co2 <= 65535 or not 0 <= rh <= 100:
        raise ValueError("CO₂ 或濕度超出範圍")
    return int(co2), temp, rh


def save_reading(data, folder=DATA):
    """依電腦接收時間分年、月存檔，回傳 CO₂ 濃度。"""
    co2, temp, rh = check_reading(data)
    now = datetime.now()
    path = folder / now.strftime("%Y/%m/%Y-%m-%d.csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        if file.tell() == 0:
            writer.writerow(FIELDS)
        writer.writerow([now.isoformat(timespec="seconds"), co2, temp, rh])
    return co2


def find_files(folder):
    """遞迴找出每日 CSV，遇到檔案或空目錄就停止往下找。"""
    files = []
    try:
        if folder.is_symlink():
            return []
        if folder.is_file():
            if folder.suffix == ".csv":
                return [folder]
            return []
        if folder.is_dir():
            for item in sorted(folder.iterdir()):
                files.extend(find_files(item))
    except OSError as error:
        print("無法讀取目錄", error)
    return files


def read_co2(path):
    """讀取一日的 CO₂ 序列，略過損壞的紀錄。"""
    values = []
    try:
        with open(path, encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                try:
                    datetime.fromisoformat(row["time"])
                    co2, temp, rh = check_reading(row)
                    values.append(co2)
                except (KeyError, ValueError, TypeError, OverflowError):
                    print("略過異常資料", path.name)
    except (OSError, UnicodeError, csv.Error) as error:
        print("讀檔失敗", error)
    return values
