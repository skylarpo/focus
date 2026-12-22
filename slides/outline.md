# FocusGuard 簡報大綱

共 17 頁，2026-12-22 草稿。姓名薄淇勻，學號 D1546688。班級待填。

## 1 封面

FocusGuard 智慧讀書專注輔助系統。

## 2 讀書時，我需要低干擾的提醒

讀書桌上的通風與姿勢問題

### 目前的情境

- 讀書空間缺少即時 CO₂ 讀值。

- 持續趴低時，希望裝置提醒我調整姿勢。

### 使用者故事

- 用燈色掌握 CO₂ 狀態，再自行決定是否通風。

- 讀書結束後查詢當日 CO₂ 紀錄與統計。

口述提示　先描述自己讀書時的實際情境，再說明通風由使用者決定。避免把專題門檻說成健康診斷。

依據　FocusGuard 專案原始碼與 README

## 3 先完成量測、提示與每日紀錄

現有功能已有程式，整體運作仍待實機驗收

### 本次保留的功能

- SCD41 量測，RGB 顯示空氣狀態。

- HC-SR04 偵測持續靠近，蜂鳴器提醒。

- 番茄鐘與 Dashboard 暫停、繼續。

- Python 訂閱 MQTT、CSV 存檔、每日統計。

### 後續工作

- 校正姿勢門檻並確認實際接線。

- 補拍板子、Dashboard 與提醒動作。

- 有餘裕再加入離線通知與靜音。

口述提示　課程必做包含檔案與 MQTT。每日統計保留最基本的平均、最高和最低值，額外繪圖先省略。

依據　FocusGuard 專案原始碼與 README

## 4 資料經 Broker 分送到介面與電腦

圖 4-1 系統架構與網路路徑

ESP32 經 Wi-Fi 和 AP 連上 Mosquitto。Node-RED 與電腦 Python 各自訂閱 Broker。

口述提示　沿著架構圖介紹。ESP32 的本機燈號不依賴電腦統計。Node-RED 與 Python 各自訂閱 MQTT，電腦負責檔案。

依據　FocusGuard 專案原始碼與 README

## 5 裝置以麵包板整合並固定於底板

圖 3-1 裝置設備爆炸圖，依現有程式接腳繪製

![圖 3-1 裝置設備爆炸圖](../docs/assets/exploded.png)

口述提示　由上往下介紹感測器、ESP32、杜邦線、麵包板和固定底板。這是裝配規劃示意，尺寸與固定件待實機確認。

依據　ESP32 程式腳位；Sensirion SCD4x Datasheet 第 4 頁；HC-SR04 Datasheet 第 1 頁；ESP32 Datasheet

## 6 訊號接腳與供電分開核對

表 3-1 硬體清單與接線規劃

| 元件／數量 | 接腳對應 | 供電／訊號 | 備註 |
|---|---|---|---|

| SCD41 ×1 | SDA 19，SCL 18 | 規劃 3.3 V | 依模組標示確認供電 |
| HC-SR04 ×1 | TRIG 25，ECHO 26 | 5 V／3.3 V | ECHO 必須先分壓 |
| RGB LED ×1 | R32，G33，B13 | 3.3 V PWM | 各串 220 Ω，共陰極規劃 |
| 被動蜂鳴器 ×1 | 訊號 27，負端 GND | 3.3 V PWM | 型號與電流待確認 |
| ESP32 ×1 | USB 與 GND | USB 5 V | 所有元件共地 |
| 麵包板／線材／底板 | 依接線表配置 | 電源軌分開 | 底板及支架待固定 |

口述提示　先確認開發板和模組型號，再照標籤接電源。表中的 3.3 V 為本專題規劃，不代表所有轉接板都有相同輸入腳。ECHO 分壓阻值待實物核對。

依據　現有 GPIO 設定；https://sensirion.com/media/documents/E0F04247/631EF271/CD_DS_SCD40_SCD41_Datasheet_D1.pdf；https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf；https://documentation.espressif.com/esp32_datasheet_en.pdf

## 7 Topic 分開處理空氣、姿勢與計時

共同前綴 D1546688/aita/esp32/focus_guard

| 後綴 | 方向 | 內容 | QoS／Retain |
|---|---|---|---|

| /air | ESP32 發布 | co2_ppm、temperature_c、humidity_pct | 0／否 |
| /posture | ESP32 發布 | distance_cm、status | 0／否 |
| /timer | ESP32 發布 | round、phase、remaining | 0／否 |
| /timer/set | Dashboard 發布 | pause、resume | 0／否 |

口述提示　ESP32 和電腦連到相同私人網路的 Mosquitto 1883。瀏覽器開啟 Node-RED 1880。QoS 0 可能漏訊息，控制後要觀察裝置回報。

依據　FocusGuard 專案原始碼與 README

## 8 兩個 Python 模組分工接收與存檔

保留課堂常見的 def、條件、迴圈、串列與字典

### main.py

- main() 驗證選單輸入。

- on_message() 解析 MQTT 資料。

- statistics() 回傳筆數、平均及極值。

- show_daily() 格式化每日輸出。

### storage.py

- check_reading() 檢查有效數值。

- save_reading() 用 with open 寫 CSV。

- find_files() 遞迴搜尋每日檔案。

- read_co2() 略過損壞紀錄。

口述提示　選 on_message 和 save_reading 各講一次參數與回傳值。資料用 dict 表示一筆，list 收集歷史濃度。

依據　FocusGuard 專案原始碼與 README

## 9 年度與月份目錄適合用遞迴查找

find_files() 的終止條件是檔案、空目錄或不存在的路徑

年度、月份與每日 CSV 組成巢狀目錄。遞迴掃描每個子目錄，最後彙整檔案清單。

口述提示　每一個子目錄都套用相同的查找方法。函式遇到 CSV 回傳清單，遇到空目錄不再呼叫自己，最後把清單合併。符號連結直接略過，以免循環。

依據　FocusGuard 專案原始碼與 README

## 10 Dashboard 已有介面，等待完整聯測

現有截圖仍顯示 Waiting for data，數字不能證明目前連線正常

![現有 Dashboard 截圖](../docs/assets/dashboard-existing.png)

右側流程依 flow.json 重繪，正式版本需補 Node-RED 編輯器截圖。

口述提示　左側是現有截圖，含重複 CO₂ 儀表和等待資料文字。右側依 flow.json 畫出處理路徑，正式繳交前補 Node-RED 編輯器與即時 Dashboard 截圖。

依據　使用者現有 Node-RED Dashboard.png；node-red/flow.json

## 11 每日 CSV 可以離線讀回統計

以下為模擬 MQTT 測試結果，採接收端電腦的本機日期

模擬 MQTT 輸入 800、1200 ppm，存成 2 筆 CSV，平均 1000.0 ppm，最低 800，最高 1200。

口述提示　示範 uv run main.py，說明 1 接收、Ctrl+C 返回、2 查統計。指出平均是有效樣本的算術平均，無法補回離線時的量測。

依據　docs/tests.md，本機 Mosquitto 模擬測試紀錄

## 12 有效與異常資料都已有測試

目前驗證範圍為電腦端，板子測試保留待驗收

| 編號 | 輸入／情境 | 預期輸出 | 實際輸出 | 結果 |
|---|---|---|---|---|

| T1 | 錯誤 JSON、缺欄、null | 拒絕存檔 | 未建立 CSV | 通過 |
| T2 | NaN、布林值、濕度 101 | 拒絕存檔 | 未建立 CSV | 通過 |
| T3 | 799、900、1100 與壞列 | 保留 3 筆 | 平均 933.0 ppm | 通過 |
| T4 | MQTT 800、1200 | 2 筆存檔可回讀 | 平均 1000.0 ppm | 通過 |
| T5 | 板子、斷線、燈色與告警 | 依規劃動作 | 待實機驗收 | 待測 |

口述提示　T1 至 T3 可執行 tests/check.py 重現。T4 為先前本機 Broker 的暫存測試。T5 沒有板子，目前不能填通過。

依據　tests/check.py；docs/tests.md

## 13 將異常限制在單筆資料或單次連線

錯誤發生後，使用者仍可查詢歷史紀錄

| 遇到的問題 | 處理方法 | 目前限制 |
|---|---|---|

| MQTT JSON 損壞 | try/except 拒絕該筆 | 不寫入錯誤資料 |
| CSV 有壞列 | 驗證後略過，繼續讀取 | 可讀到的有效列仍參與統計 |
| 首次連不上 Broker | 回到選單，顯示檢查提示 | 需恢復網路後重選接收 |
| 多處空氣狀態不一致 | 以專題門檻比對各端 | ESP32 status 仍待統一 |
| 設定檔曾被追蹤 | 加入 .gitignore 與範例檔 | 歷史帳密仍需更換 |

口述提示　選擇自己能解釋的問題口述。說明 900 ppm 在電腦是注意，ESP32 原始 status 仍是正常，這是目前已知差異。不要把仍待完成的項目講成已解決。

依據　FocusGuard 專案原始碼與 README

## 14 必要的課程技術都有對應位置

以 Final_project.pdf 第 3.1 節核對

| 課程項目 | 對應實作 | 檢核 |
|---|---|---|

| CLI 與流程控制 | input 驗證、if/elif、迴圈 | 已實作 |
| list、dict、自訂函式 | 資料序列、讀值字典、函式拆分 | 已實作 |
| 遞迴、模組 | find_files、main／storage | 已實作 |
| 檔案與例外 | CSV、with open、try/except | 測試通過 |
| uv 與版本控制 | pyproject.toml、uv.lock、Git commit | 已提交至本機 |
| ESP32、MQTT、Node-RED | 感測、提示、發布訂閱、儀表 | 程式已有，待聯測 |

口述提示　不要只讀表格，直接指出程式碼對應的位置。統計加繪圖是加分項，本版保留基本統計，沒有另做繪圖。

依據　Final_project.pdf 第 3.1、3.2 節；FocusGuard 原始碼

## 15 影片以一次完整操作展示資料流程

預計 8 分鐘，實機段落於拿到板子後補拍

預計 8 分鐘，詳細時間與分鏡見 [影片大綱](../video/outline.md)。

口述提示　口述一定用本人聲音。現在可先錄情境、圖解和 Python 導讀。實機段落必須拍到自己的板子與 Dashboard 更新，模擬資料只能標為測試。

依據　Final_project.pdf 第 4.2 節；video/outline.md

## 16 電腦端已完成，下一步驗證整體運作

把目前的成果與後續目標分開說明

### 目前成果

- MQTT 接收、每日 CSV 與統計已有測試。

- Git 已保存 Python 與文件修改。

- 完成爆炸圖與網路規劃圖。

### 拿到板子後

- 測試 CO₂ 燈色與姿勢提醒。

- 檢查暫停、繼續和網路重連。

- 補即時截圖、影片與測試結果。

- 確認接線與固定底板後更新圖面。

口述提示　用實際已完成的軟體成果結尾。未來工作先列實機驗收，再提可選功能。

依據　FocusGuard 專案原始碼與 README

## 17 參考資料與 AI 使用聲明

本頁仍需補上本人實際修改與驗證內容

- 課程期末專題規定、Thonny 課堂範例與既有 FocusGuard 程式。

- Sensirion SCD4x Datasheet、HC-SR04 Datasheet、Espressif ESP32 Datasheet。

- OpenAI Codex 協助 Python 接收存檔、測試、圖面、簡報草稿及影片分鏡。

- 已執行的模擬驗證由 Codex 協助完成。

- ［待本人補充］我實際修改的程式與親自完成的測試。

口述提示　依規定逐項說明 AI 用在哪裡。本人還沒做的驗證不要填成完成。講解前應能逐行說明程式。

依據　Final_project.pdf 第 4.3 節 AI 規定；https://sensirion.com/media/documents/E0F04247/631EF271/CD_DS_SCD40_SCD41_Datasheet_D1.pdf；https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf；https://documentation.espressif.com/esp32_datasheet_en.pdf