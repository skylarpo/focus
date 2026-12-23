# FocusGuard 智慧讀書專注輔助系統

ESP32 用燈色提醒通風，用蜂鳴器提醒坐姿，電腦記錄環境資料並計算每日 CO₂ 濃度。

## 使用情境

讀書時我不想一直看螢幕。燈變橘色時，我知道可以開窗通風。讀書結束後，我能查詢當天記錄到的最高值和平均值。

## 硬體與接線

|元件|ESP32 接線與用途|
|---|---|
|ESP32、USB 供電、麵包板、杜邦線|共地，電源依實際模組確認|
|SCD41|SDA 19、SCL 18，量測 CO₂、溫度、濕度|
|RGB LED|紅 32、綠 33、藍 13，各串 220 Ω|
|HC-SR04|TRIG 25、ECHO 經分壓接 26|
|被動蜂鳴器|27，姿勢和計時提醒|

## 系統架構與裝置

```mermaid
flowchart LR
 S[SCD41 與 HC-SR04] --> E[ESP32]
 E --> L[RGB LED 與蜂鳴器]
 E <-->|Wi-Fi| A[無線基地台]
 A <-->|TCP 1883| M[Mosquitto]
 M <--> N[Node-RED Dashboard]
 M --> P[電腦 Python]
 P --> C[每日 CSV]
 C --> D[每日 CO₂ 統計]
```

![圖 3-1 裝置設備爆炸圖](docs/assets/exploded.png)

[接線與供電規劃](docs/hardware.md)。圖面依目前程式繪製，固定件與模組供電仍待實物確認。

## MQTT Topic 規劃表

共同前綴為 `D1546688/aita/esp32/focus_guard`。下表為發送端設定。

|後綴|方向|內容|QoS / Retain|
|---|---|---|---|
|/air|ESP32 → Python、Dashboard|co2_ppm、temperature_c、humidity_pct、led、status|0 / 否|
|/posture|ESP32 → Dashboard|distance_cm、status|0 / 否|
|/timer|ESP32 → Dashboard|round、phase、remaining|0 / 否|
|/timer/set|Dashboard → ESP32|pause 或 resume|0 / 否|

量測會定期更新，採 QoS 0 降低負擔。指令沿用現有設定，可能漏送，需查看倒數是否改變。停用保留訊息以免重播舊指令或把舊量測當成新資料。

## 安裝與執行

1. 電腦安裝 uv。從本專案根目錄執行以下指令，沒有硬體也能選 2 查詢或選 0 離開。

   ```sh
   cd src
   uv sync --locked
   uv run main.py
   ```

2. 若已有 Broker，把根目錄的 local_mqtt_config.example.py 複製為 local_mqtt_config.py，填入位址與帳密。若要另建 Broker，可在 Apple Silicon Mac 安裝 Homebrew Mosquitto，於專案根目錄執行 ./start_broker.command。腳本會依 en0 位址重建本機設定，請勿與既有 Broker 同時啟動。僅在私人網路使用，1883 未加密。
3. 複製 wifi_config.example.py 為 wifi_config.py 並填妥。用 Thonny 將兩份實際設定、esp32/ 下的 focus_monitor.py、air_mqtt.py、pomodoro.py、posture_v2.py、scd41_led.py 傳到裝有 umqtt.simple 的 MicroPython 板子根目錄。執行 focus_monitor.py。其餘檔案供個別測試。
4. 電腦選 1 開始接收，Ctrl+C 回選單，再選 2。資料存於 src/data/年/月/日期.csv，時間採電腦本機時間。每日統計以有效樣本計算算術平均、最低與最高值。程式不會補回離線期間的讀值。
5. Node-RED 安裝 node-red-dashboard，匯入 [flow.json](node-red/flow.json)。編輯 focusguard Broker，將 localhost 改成設定檔中的實際位址，填好帳密後部署，開啟 http://localhost:1880/ui 。
6. 在 src/ 執行 `uv run ../tests/check.py` 驗證異常資料和統計。[測試紀錄](docs/tests.md)

## 已知問題與未來工作

- 首次連線失敗時回選單，確認網路後重選 1。連線後斷線由 Paho 重試，成功後重新訂閱。ESP32 會嘗試重連，無效距離不觸發提醒，空氣感測逾時亮藍燈。Dashboard 舊資料可能仍顯示。
- 番茄鐘預設為展示模式。正式使用時將 pomodoro.py 的 TEST_MODE 改為 False。
- 尚需實機驗收。電腦與 Dashboard 將 800–999 ppm 顯示為注意，ESP32 原始 status 仍為正常。
- 曾提交過的帳密需更換。請勿上傳真實設定或包含 .git 的整個資料夾。

## 參考資料與 AI 使用聲明

依據《115-1 基礎程式設計（一）期末專題》第 3、4 節、課堂範例與原有 ESP32 程式。電腦端採用 Eclipse Paho MQTT、Python csv 與 pathlib。使用 OpenAI Codex 協助撰寫電腦端、測試、整理流程與文件。本人確認 CO₂ 更新、燈色、持續靠近提醒及番茄鐘暫停／繼續成功。電腦端模擬測試由 Codex 協助執行。


## 簡報與影片準備

- [17 頁簡報 PDF 草稿](slides/final_project_draft.pdf)與[簡報大綱](slides/outline.md)，含逐頁口述提示。
- [8 分鐘影片大綱與分鏡](video/outline.md)。
- [Python 測試紀錄](docs/tests.md)。

本次作者資料為 D1546688 薄淇勻，班級待補。簡報中既有 Dashboard 截圖仍顯示等待資料，須於實機聯測後更新。
