# 裝置設備爆炸圖與接線規劃

![圖 3-1 FocusGuard 裝置設備爆炸圖](assets/exploded.png)

圖 3-1 依目前程式接腳繪製，元件垂直分離表示裝配關係，非實際尺寸或精確孔位。開放式固定底板為規劃方案，取得板子後再確認模組方向與支架。SVG 原始圖可編輯，簡報中也保留可編輯的線條、文字與圖形。

|元件|元件腳位|ESP32 腳位|電壓|備註|
|---|---|---|---|---|
|SCD41|SDA、SCL|19、18|供電規劃 3.3 V|實際轉接板供電腳與上拉依模組標示核對|
|SCD41|VDD／VIN、GND|3V3、GND|3.3 V|須確認板上電源容量及型號|
|HC-SR04|TRIG|25|3.3 V 訊號|依原有接線規劃|
|HC-SR04|ECHO|分壓後接 26|分壓至 3.3 V 邏輯範圍|不得將 5 V ECHO 直接接入 GPIO，阻值待核對|
|HC-SR04|VCC、GND|板上 5 V 電源、GND|5 V|依開發板標示確認 5 V 腳|
|RGB LED|R、G、B|32、33、13|3.3 V PWM|各串 220 Ω|
|RGB LED|共用腳|GND|0 V|目前 COMMON_ANODE=False，按共陰極規劃|
|被動蜂鳴器|訊號、負端|27、GND|3.3 V PWM|依實際型號確認可驅動電流|
|ESP32|USB|USB 線|USB 5 V|板上穩壓供 GPIO，所有元件共地|

HC-SR04 以 5 V 供電，見 [HC-SR04 Datasheet 第 1 頁](https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf)。SCD4x 晶片供電範圍可參考 [Sensirion Datasheet 第 4 頁](https://sensirion.com/media/documents/E0F04247/631EF271/CD_DS_SCD40_SCD41_Datasheet_D1.pdf)，本專題先按 3.3 V 方案繪製，仍需核對轉接板。ESP32 訊號及電氣規格見 [Espressif ESP32 Datasheet](https://documentation.espressif.com/esp32_datasheet_en.pdf)。
