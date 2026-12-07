# 馬達的類型與驅動

探討多種馬達的教材：直流馬達、TT 減速馬達、步進馬達、RC 舵機與工業伺服馬達的構造、差異與控制方法，以及驅動板與 Arduino 實作專題。

用瀏覽器開啟 [index.html](index.html) 進入索引頁（b01 版，也是 GitHub Pages 的首頁）。原版講義的索引在 [index-original.html](index-original.html)。每份講義都有互動 HTML 頁面，以及內容相同的 Markdown 版本。

**b01 版**：五份講義另有改寫版（檔名加 `-b01`，從首頁 [index.html](index.html) 進入），敘述與解釋更完整，圖也改得更好對應實作。原版檔案保持不變。b01 另新增 [tinkercad-b01](tinkercad-b01.html)：用 Tinkercad 線上模擬直流馬達、TT 馬達與舵機。

b01 另新增兩份沒有原版的講義：`tinkercad-b01`（用 Tinkercad 線上模擬）與 `current-b01`（電流與驅動原理：為什麼馬達不能直接接 Arduino、H 橋的電流路徑）。

## 學習路線

| 順序 | 講義 | 內容 |
|---|---|---|
| 1 | [motor-types](motor-types.html)（[md](motor-types.md)） | 五種馬達總覽、比較與選型，直流馬達深入到 PID |
| 2 | [dc-motor](dc-motor.html)（[md](dc-motor.md)） | 有刷直流馬達：結構、動態模擬、H 橋與 PWM、閉迴路控制 |
| 3 | [motor-controllers](motor-controllers.html)（[md](motor-controllers.md)） | L298N 與 PCA9685 驅動板 |
| 4 | [tt-motor](tt-motor.html)（[md](tt-motor.md)） | TT 馬達兩輪車底盤 Arduino 實作 |
| 5 | [mg996r-servo](mg996r-servo.html)（[md](mg996r-servo.md)） | MG996R 伺服馬達 Arduino 實作 |

其他版本：`motor-types-gemini-4-carbon-medium.html`、`types-gemini-4-argon-medium.html`。課程大綱見 `types.md`。

## 更新 Markdown 版本

實作講義的 `.md` 由 HTML 轉出，修改 HTML 後執行：

```
node tools/html2md.js mg996r-servo.html
```

b01 版的兩個互動頁用專用腳本（在 `tools/b01/`）：

```
node tools/b01/dc-motor-conv.js dc-motor-b01.html tmp.md
node tools/b01/dc-motor-post.js tmp.md dc-motor-b01.md
node tools/b01/motor-types-md.js motor-types-b01.html motor-types.md motor-types-b01.md
```

## 來源

內容取自 [joelhoty/Course](https://github.com/joelhoty/Course) 的 `教材庫/Motors` 資料夾。
