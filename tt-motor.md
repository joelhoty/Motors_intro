# TT 馬達的 Arduino 實作：兩輪車底盤

> 本文件與 [tt-motor.html](tt-motor.html) 內容相同。接線圖請開啟該頁面觀看。

用一塊 Arduino Uno 和一片 L298N 驅動兩顆 TT 馬達。從材料清單、完整接線，到五支逐步加功能的程式：先讓一顆馬達轉起來，最後讓車子走直線。

---

## 規劃：要做出什麼

> **重點**：兩顆 TT 馬達各帶一個輪子，左右輪可以分別控制轉速與方向。兩輪同速就前進，一快一慢就轉彎，一正一反就原地旋轉。這種配置叫差速驅動。

TT 馬達的原理與特性在[馬達總覽頁](https://claude.ai/artifact/SYDxf4HMuPHtGMJE1Bxcs3)的「TT 馬達」一節有動態模擬。這一頁只談動手做。先複習三個會直接影響實作的特性：

- 它是一顆直流馬達加減速齒輪，所以控制方法就是 H 橋加 PWM。
- PWM 太小時不會轉，這段範圍叫**啟動死區**。每顆馬達的死區不一樣。
- 兩顆馬達給同樣的 PWM，轉速不會相同，所以車子會偏向一邊。

實作分成五個階段，每個階段一支程式，都可以單獨燒錄測試：

| 階段 | 目標 | 學到什麼 | 需要的額外材料 |
|---|---|---|---|
| 程式 1 | 讓左馬達正轉、停止、反轉 | 驅動器三支腳位的作用 | 無 |
| 程式 2 | 兩顆馬達一起動：前進、後退、轉彎、煞車 | 差速驅動、滑行與煞車的差別 | 無 |
| 程式 3 | 量出每顆馬達的死區並補償，修正左右輪差異 | 死區補償、開迴路校正的極限 | 無 |
| 程式 4 | 緩啟動與緩停止 | 不用 `delay()` 的計時寫法 | 無 |
| 程式 5 | 用測速碼盤量轉速，自動維持兩輪同速 | 中斷、測速、PI 閉迴路控制 | 測速碼盤與光遮斷模組各 2 個 |

---

## 驅動器怎麼選：沒有「L293N」這個型號

常見的是兩個名字很像的零件，容易混在一起：**L298N**（紅色的模組，上面有一顆直立的大晶片和散熱片）和 **L293D**（16 支腳的小晶片，也常見於 Arduino 馬達擴充板）。兩者都能同時驅動兩顆直流馬達，控制腳位的邏輯也相同，差別在能承受的電流。

|   | L298N 模組 | L293D 晶片 | TB6612FNG 模組 |
|---|---|---|---|
| 每通道連續電流 | 2 A | 0.6 A | 1.2 A |
| 瞬間最大電流 | 3 A | 1.2 A | 3.2 A |
| 馬達電壓範圍 | 5–35 V | 4.5–36 V | 2.5–13.5 V |
| 本身吃掉的電壓 | 約 2 V | 約 2.5 V | 約 0.2 V |
| 外型 | 模組，螺絲端子，附散熱片與 5 V 穩壓 | DIP 晶片，要插麵包板自己接線 | 小模組，要焊排針 |
| 適不適合兩顆 TT 馬達 | 適合，電流餘裕大 | 勉強。TT 馬達卡住時電流超過 1 A，會超出它的額定值 | 適合，效率最好 |

這份實作採用 **L298N 模組**。理由是它最容易買到、用螺絲端子不必焊接、電流餘裕足夠，而且板子上的 5 V 穩壓可以順便供電給 Arduino。它的缺點是會吃掉約 2 V，所以電池電壓要選高一點，下一節說明。

如果你手上的是 L293D，程式完全不用改，只有接線位置不同，對照表放在[接線一節的最後](#l293d)。

---

## 材料清單

### 必要材料

| 品項 | 規格 | 數量 | 說明 |
|---|---|---|---|
| Arduino Uno R3 | 或相容板，附 USB 線 | 1 | 控制器 |
| L298N 馬達驅動模組 | 雙 H 橋，附 5 V 穩壓 | 1 | 一片可驅動兩顆馬達 |
| TT 減速馬達 | 3–6 V，減速比 1:48，雙出軸 | 2 | 雙出軸的另一端之後可以裝測速碼盤 |
| 輪子 | 直徑 65 mm，TT 馬達專用 | 2 | 通常與馬達成套販售 |
| 萬向輪 | 牛眼輪或小腳輪 | 1 | 當第三個支撐點 |
| 底盤 | 壓克力兩輪車底盤，附馬達固定片與螺絲 | 1 | 也可以用厚紙板或木板自製 |
| 18650 鋰電池 | 3.7 V，有保護板 | 2 | 串聯得到 7.4 V |
| 18650 電池盒 | 兩節串聯，附開關與引線 | 1 | 沒有開關的話另外加一個 |
| 杜邦線 | 公對母 20 cm | 10 | L298N 排針接 Arduino |
| 多芯電線 | 22–24 AWG，紅黑各一段 | 少許 | 馬達與電源接線；馬達若已焊好引線可省略 |
| 陶瓷電容 | 0.1 µF（標示 104） | 2 | 焊在每顆馬達的兩個端子之間，抑制雜訊 |

### 程式 5 才需要的材料

| 品項 | 規格 | 數量 | 說明 |
|---|---|---|---|
| 測速碼盤 | 20 格，TT 馬達專用 | 2 | 套在馬達雙出軸的內側那一端 |
| 光遮斷測速模組 | 槽型光耦，數位輸出（常見型號 FC-03、HC-020K） | 2 | 碼盤的齒要能通過它的槽 |
| 杜邦線 | 公對母 20 cm | 6 | 每個模組三條：VCC、GND、訊號 |

### 工具

- 小型十字與一字螺絲起子：鎖 L298N 的端子與底盤螺絲。
- 烙鐵與焊錫：馬達沒有預先焊線時需要，焊電容也需要。
- 三用電表：強烈建議。用來確認電池電壓、極性與接線有沒有通。
- 18650 充電器。

---

## 電源：為什麼用 7.4 V

TT 馬達的額定電壓是 3–6 V，直覺會選 4 顆 3 號電池（6 V）。問題是 L298N 內部用的是舊式的電晶體，電流流過時會損失約 2 V。接上 6 V 電池，馬達實際只拿到 4 V 左右，車子會明顯沒力。

改用兩節 18650 串聯，標稱 7.4 V，充飽時 8.4 V。扣掉 L298N 的 2 V，馬達得到 5.4–6.4 V，剛好落在額定範圍的上緣。

| 電源 | 電池電壓 | 馬達實際得到 | 評價 |
|---|---|---|---|
| 4 × 3 號電池 | 6 V | 約 4 V | 偏弱，電池稍微沒電就推不動。而且 L298N 的 5V 端子在這個電壓下輸出不足，Arduino 要另外供電 |
| 2 × 18650 | 7.4 V | 約 5.4 V | 建議。可充電，容量大 |
| 6 × 3 號電池 | 9 V | 約 7 V | 可用，但略高於額定，PWM 不要長時間開滿 |
| 方形 9 V 電池 | 9 V | 不穩定 | 不要用。它供不出馬達需要的電流，電壓會瞬間掉下去 |

### Arduino 的電從哪裡來

L298N 上的 `+12V` 與 `+5V` 兩個端子方向相反：`+12V` 是輸入，電池的電從這裡進來推馬達；`+5V` 是輸出，板上有一顆穩壓晶片把電池的電降成 5 V 送出來。所以它們不是兩組電源，而是一進一出。

只要電池電壓在 7 到 12 V 之間，並保留板上標示 `5V-EN` 的跳線帽，`+5V` 端子就會穩定輸出 5 V。把它接到 Arduino 的 `5V` 腳位，一組電池就能同時供應馬達與 Arduino。這條線是選配的：如果 Arduino 已經由 USB 或其他電源供電，就不要接它，只接 GND。

電池電壓低於 7 V 時（例如 4 顆 3 號電池的 6 V），穩壓晶片的輸入不夠，`+5V` 端子送不出足夠的電壓，Arduino 會不穩定。這是不建議用 4 顆 3 號電池搭配 L298N 的第二個原因。如果一定要用 4 顆電池，驅動器請換成 TB6612FNG 或 DRV8833。

> **注意**：**上傳程式時先關掉電池開關。**這時 Arduino 由 USB 供電就夠了。USB 和電池同時供電到 `5V` 腳位，兩個電源會互相推擠，雖然短時間通常不會壞，但沒有必要冒這個險。上傳完拔掉 USB，再打開電池開關。

### 一定要共地

電池的負極、L298N 的 `GND`、Arduino 的 `GND` 三者必須接在一起。Arduino 送出的訊號是「相對於它自己的 GND」的電壓，L298N 的 GND 如果沒有和它相連，就讀不懂這些訊號，馬達會亂轉或完全不動。這是初學者最常漏掉的一條線。

---

## 完整接線

接線前先做兩件事：拔掉 L298N 上 `ENA` 與 `ENB` 兩個位置的跳線帽，保留 `5V-EN` 的跳線帽。`ENA`、`ENB` 的跳線帽如果留著，馬達會永遠全速，程式無法調速。

### 線路圖

> **圖**：接線圖：電池、L298N、Arduino Uno 與左右兩顆 TT 馬達。請開啟 [tt-motor.html](tt-motor.html) 觀看。下方的表格列出同樣的接線。

### 實物配置圖

上面的線路圖只表示「誰接到誰」。實際的零件外觀與接線位置大致如下。L298N 上的螺絲端子要用螺絲起子鎖緊，排針則用杜邦線插上。

> **圖**：實物配置圖：兩顆 TT 馬達、L298N 模組、18650 電池盒與 Arduino Uno 的實際接線樣子。請開啟 [tt-motor.html](tt-motor.html) 觀看。示意圖，比例與零件外觀僅供辨識。不同廠牌的 L298N 模組，端子與排針的排列可能略有不同，請以板子上印的字為準。杜邦線的顏色可以任意選，圖中用不同顏色只是為了分辨。

### 電源線：4 條

| 從 | 接到 | 說明 |
|---|---|---|
| 電池盒紅線（＋） | L298N +12V | 端子標示 12V，實際接 7.4 V。經過開關 |
| 電池盒黑線（−） | L298N GND | 和下一條鎖在同一個端子 |
| L298N GND | Arduino GND | 共地，不可省略 |
| L298N +5V | Arduino 5V | 由 L298N 的穩壓供電給 Arduino |

### 控制線：6 條

| L298N | Arduino | 作用 |
|---|---|---|
| ENA | D5（PWM） | 左馬達的速度 |
| IN1 | D7 | 左馬達的方向 |
| IN2 | D8 | 左馬達的方向 |
| IN3 | D9 | 右馬達的方向 |
| IN4 | D10 | 右馬達的方向 |
| ENB | D6（PWM） | 右馬達的速度 |

速度腳位選 D5 和 D6，是因為這兩支腳位由同一個計時器產生 PWM，頻率相同（約 980 Hz），左右兩顆馬達的行為才會一致。

### 馬達線：4 條

| L298N | 接到 | 說明 |
|---|---|---|
| OUT1、OUT2 | 左馬達的兩個端子 | 哪一條接哪一個端子先不用管。方向反了可以對調兩條線，或在程式裡改一個設定 |
| OUT3、OUT4 | 右馬達的兩個端子 | 哪一條接哪一個端子先不用管。方向反了可以對調兩條線，或在程式裡改一個設定 |

兩顆馬達在車上是左右對稱、面對面安裝的。所以同樣的電流方向，一顆會讓車子前進，另一顆會讓車子後退。這是正常的，程式 2 會處理。

### 程式 5 才要接的測速模組：每個 3 條

| 測速模組 | 左輪接到 | 右輪接到 | 說明 |
|---|---|---|---|
| VCC | Arduino 5V | Arduino 5V | 5V 腳位只有一個，用麵包板或一分多的杜邦線分出來 |
| GND | Arduino GND | Arduino GND |   |
| OUT（或 D0） | D2 | D3 | Uno 只有 D2、D3 支援外部中斷 |

### 通電前的檢查

1. 用三用電表量電池盒輸出，確認約 7–8.4 V，並確認紅線是正極。
2. 確認電池正極接的是 `+12V` 端子，不是 `+5V`。接錯會燒掉模組或 Arduino。
3. 確認三個 GND 連在一起。
4. 確認 `ENA`、`ENB` 的跳線帽已拔掉。
5. 把車子架高，讓兩個輪子懸空。第一次測試不要讓它在桌上跑。

### 如果你用的是 L293D 晶片

程式不用改，Arduino 這一端的腳位也相同，只是驅動器那一端換成晶片的腳位編號。晶片缺口朝上時，左上角是第 1 腳，逆時針編號。

| 作用 | L298N 模組 | L293D 腳位 | 接到 |
|---|---|---|---|
| 左馬達速度 | ENA | 1（EN1,2） | D5 |
| 左馬達方向 | IN1、IN2 | 2、7 | D7、D8 |
| 左馬達輸出 | OUT1、OUT2 | 3、6 | 左馬達 |
| 右馬達速度 | ENB | 9（EN3,4） | D6 |
| 右馬達方向 | IN3、IN4 | 10、15 | D9、D10 |
| 右馬達輸出 | OUT3、OUT4 | 11、14 | 右馬達 |
| 馬達電源 | +12V | 8（VS） | 電池＋ |
| 邏輯電源 | +5V（輸出） | 16（VSS） | Arduino 5V |
| 接地 | GND | 4、5、12、13 | 電池− 與 Arduino GND |

L293D 沒有 5 V 穩壓，第 16 腳是「需要」5 V，不是「提供」5 V。Arduino 要另外供電：從 USB，或把電池接到 Arduino 的 `VIN`。另外它每通道只能連續供應 0.6 A，TT 馬達被卡住時會超過，晶片會發燙，測試時不要讓輪子長時間堵住。

---

## 程式

五支程式都使用相同的腳位定義。每一支都是完整的，可以直接貼到 Arduino IDE 上傳。這些程式還沒有在實體電路上測試過，PWM 數值與死區要依你的馬達調整。

### 先弄懂驅動器的三支腳位

L298N 的每一顆馬達由三支腳位控制。兩支 `IN` 決定方向，一支 `EN` 決定給多少電。`EN`（ENA、ENB）的三種用法、跳線帽下面兩根針的差別與常見錯誤，在[馬達控制器教學](https://claude.ai/artifact/GE7pnSWVu7xbq7yPF9r7qL)的「ENA 與 ENB」一節有完整說明。

| IN1 | IN2 | ENA | 左馬達的動作 |
|---|---|---|---|
| HIGH | LOW | PWM 0–255 | 正轉，數字越大越快 |
| LOW | HIGH | PWM 0–255 | 反轉 |
| 任意 | 任意 | 0 | 滑行：斷電，靠慣性慢慢停 |
| HIGH | HIGH | 255 | 煞車：馬達兩端短接，快速停止 |
| LOW | LOW | 255 | 煞車，效果同上 |

### 程式 1：讓一顆馬達轉起來

只控制左馬達。正轉兩秒、停一秒、反轉兩秒、停一秒，不斷重複。如果這支程式能動，表示電源、共地和左邊的接線都正確。

```cpp
// 程式 1：單顆馬達測試（左馬達）
const int ENA = 5;   // 左馬達速度，PWM
const int IN1 = 7;   // 左馬達方向
const int IN2 = 8;

void setup() {
  pinMode(ENA, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
}

void loop() {
  digitalWrite(IN1, HIGH);   // 正轉
  digitalWrite(IN2, LOW);
  analogWrite(ENA, 200);     // 約 78% 的電
  delay(2000);

  analogWrite(ENA, 0);       // 停止（滑行）
  delay(1000);

  digitalWrite(IN1, LOW);    // 反轉
  digitalWrite(IN2, HIGH);
  analogWrite(ENA, 200);
  delay(2000);

  analogWrite(ENA, 0);
  delay(1000);
}
```

測完左邊，把三個腳位改成 `ENB = 6`、`IN3 = 9`、`IN4 = 10` 再測一次右邊。

### 程式 2：兩顆馬達，前進、後退、轉彎、煞車

把控制一顆馬達的動作包成一個函式 `setMotor()`，速度用 −255 到 255 表示，正數前進、負數後退。再用 `drive(左, 右)` 同時指定兩輪。

第一次執行時，車子的「前進」可能有一輪往後轉。這時不用改接線，把對應的 `LEFT_REVERSED` 或 `RIGHT_REVERSED` 改成 `true` 即可。

```cpp
// 程式 2：兩顆馬達的基本動作
const int ENA = 5, IN1 = 7, IN2 = 8;    // 左馬達
const int ENB = 6, IN3 = 9, IN4 = 10;   // 右馬達

// 某一輪的「前進」方向反了，就把它改成 true
const bool LEFT_REVERSED  = false;
const bool RIGHT_REVERSED = false;

// speed：-255 ~ 255，正數前進、負數後退、0 滑行
void setMotor(int en, int inA, int inB, int speed, bool reversed) {
  speed = constrain(speed, -255, 255);
  if (reversed) speed = -speed;
  if (speed > 0) {
    digitalWrite(inA, HIGH);
    digitalWrite(inB, LOW);
  } else if (speed < 0) {
    digitalWrite(inA, LOW);
    digitalWrite(inB, HIGH);
  } else {
    digitalWrite(inA, LOW);
    digitalWrite(inB, LOW);
  }
  analogWrite(en, abs(speed));
}

void drive(int left, int right) {
  setMotor(ENA, IN1, IN2, left,  LEFT_REVERSED);
  setMotor(ENB, IN3, IN4, right, RIGHT_REVERSED);
}

void coast() {            // 滑行：斷電，慢慢停
  drive(0, 0);
}

void brake() {            // 煞車：兩顆馬達都短接，快速停
  digitalWrite(IN1, HIGH); digitalWrite(IN2, HIGH);
  digitalWrite(IN3, HIGH); digitalWrite(IN4, HIGH);
  analogWrite(ENA, 255);
  analogWrite(ENB, 255);
}

void setup() {
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  coast();
  delay(2000);            // 通電後等兩秒再動，方便把車放好
}

void loop() {
  drive(180, 180);   delay(2000);   // 前進
  brake();           delay(500);
  drive(-180, -180); delay(2000);   // 後退
  brake();           delay(500);
  drive(-160, 160);  delay(600);    // 原地左轉
  brake();           delay(500);
  drive(160, -160);  delay(600);    // 原地右轉
  brake();           delay(500);
  drive(100, 200);   delay(1500);   // 向左畫弧
  coast();           delay(2000);   // 滑行停下，可以和煞車比較
}
```

| 動作 | 左輪 | 右輪 | 呼叫 |
|---|---|---|---|
| 前進 | 前 | 前 | drive(180, 180) |
| 後退 | 後 | 後 | drive(-180, -180) |
| 原地左轉 | 後 | 前 | drive(-160, 160) |
| 原地右轉 | 前 | 後 | drive(160, -160) |
| 向左畫弧 | 慢 | 快 | drive(100, 200) |
| 滑行停止 | 斷電 | 斷電 | coast() |
| 煞車停止 | 短接 | 短接 | brake() |

### 程式 3：量出死區，補償並校正左右輪

分兩步做。第一步是量測：把車架高，打開序列埠監控視窗（鮑率 9600），程式會讓 PWM 從 0 開始每半秒加 5。記下左輪和右輪各自開始轉動時畫面上的數字，那就是它們的死區。

```cpp
// 程式 3A：量測死區。輪子懸空，看序列埠監控視窗
const int ENA = 5, IN1 = 7, IN2 = 8;
const int ENB = 6, IN3 = 9, IN4 = 10;

void setup() {
  Serial.begin(9600);
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW);
}

void loop() {
  for (int pwm = 0; pwm <= 150; pwm += 5) {
    analogWrite(ENA, pwm);
    analogWrite(ENB, pwm);
    Serial.print("PWM = ");
    Serial.println(pwm);
    delay(500);
  }
  analogWrite(ENA, 0);
  analogWrite(ENB, 0);
  Serial.println("--- 重新開始 ---");
  delay(3000);
}
```

第二步是把量到的數字填進下面的程式。`withDeadzone()` 會把命令 1–255 重新對映到「死區–255」，這樣再小的命令也能讓馬達動起來。`RIGHT_TRIM` 是修正左右輪差異的係數：讓車子在地上直走，如果偏左（右輪比較快），就把它調小一點，例如 0.95；偏右就調大。

```cpp
// 程式 3B：死區補償與左右輪校正
const int ENA = 5, IN1 = 7, IN2 = 8;
const int ENB = 6, IN3 = 9, IN4 = 10;
const bool LEFT_REVERSED = false, RIGHT_REVERSED = false;

const int   DEAD_L = 60;        // 填入程式 3A 量到的左輪死區
const int   DEAD_R = 65;        // 右輪死區
const float RIGHT_TRIM = 1.00;  // 車子偏左就調小，偏右就調大

// 把 -255~255 的命令對映到死區以外的範圍
int withDeadzone(int cmd, int dead) {
  if (cmd == 0) return 0;
  int mag = map(abs(cmd), 1, 255, dead, 255);
  return cmd > 0 ? mag : -mag;
}

void setMotor(int en, int inA, int inB, int speed, bool reversed) {
  speed = constrain(speed, -255, 255);
  if (reversed) speed = -speed;
  digitalWrite(inA, speed > 0 ? HIGH : LOW);
  digitalWrite(inB, speed < 0 ? HIGH : LOW);
  analogWrite(en, abs(speed));
}

// left、right：-255 ~ 255 的「命令」，不是實際的 PWM
void drive(int left, int right) {
  right = (int)(right * RIGHT_TRIM);
  setMotor(ENA, IN1, IN2, withDeadzone(left,  DEAD_L), LEFT_REVERSED);
  setMotor(ENB, IN3, IN4, withDeadzone(right, DEAD_R), RIGHT_REVERSED);
}

void setup() {
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  drive(0, 0);
  delay(2000);
}

void loop() {
  drive(20, 20);    delay(3000);   // 很小的命令也會動
  drive(0, 0);      delay(1000);
  drive(150, 150);  delay(3000);   // 觀察有沒有走直線，調整 RIGHT_TRIM
  drive(0, 0);      delay(3000);
}
```

這種校正有它的極限。`RIGHT_TRIM` 只在你調整時的那個速度、那個電池電量、那個地面上是準的。換了速度或電池變弱，又會開始偏。要真正解決，必須量測實際轉速，這是程式 5 做的事。

### 程式 4：緩啟動與緩停止

直接從 0 跳到全速，馬達的啟動電流很大，車子也會猛衝一下。緩啟動是讓實際送出的速度一步一步靠近目標。

這支程式不用 `delay()` 來等待，改用 `millis()` 檢查「是不是又過了 10 毫秒」。這樣 `loop()` 不會被卡住，之後要加入感測器或遙控，程式都還能即時反應。

```cpp
// 程式 4：緩啟動與緩停止（不使用 delay 計時）
const int ENA = 5, IN1 = 7, IN2 = 8;
const int ENB = 6, IN3 = 9, IN4 = 10;
const bool LEFT_REVERSED = false, RIGHT_REVERSED = false;

const int RAMP_STEP = 5;        // 每次最多改變多少
const int RAMP_INTERVAL = 10;   // 每隔幾毫秒改變一次；5 與 10 的組合約半秒從 0 到 255

int targetL = 0, targetR = 0;   // 想要的速度
int currentL = 0, currentR = 0; // 目前實際送出的速度
unsigned long lastRamp = 0;
unsigned long lastChange = 0;
int stage = 0;

void setMotor(int en, int inA, int inB, int speed, bool reversed) {
  speed = constrain(speed, -255, 255);
  if (reversed) speed = -speed;
  digitalWrite(inA, speed > 0 ? HIGH : LOW);
  digitalWrite(inB, speed < 0 ? HIGH : LOW);
  analogWrite(en, abs(speed));
}

// 讓 current 往 target 靠近一步
int approach(int current, int target) {
  if (current < target) return min(current + RAMP_STEP, target);
  if (current > target) return max(current - RAMP_STEP, target);
  return current;
}

void updateRamp() {
  if (millis() - lastRamp < RAMP_INTERVAL) return;
  lastRamp += RAMP_INTERVAL;
  currentL = approach(currentL, targetL);
  currentR = approach(currentR, targetR);
  setMotor(ENA, IN1, IN2, currentL, LEFT_REVERSED);
  setMotor(ENB, IN3, IN4, currentR, RIGHT_REVERSED);
}

void setup() {
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  lastRamp = lastChange = millis();
}

void loop() {
  updateRamp();                       // 每圈都呼叫，它自己決定要不要動作

  if (millis() - lastChange >= 3000) { // 每 3 秒換一個目標
    lastChange += 3000;
    stage = (stage + 1) % 4;
    if (stage == 0) { targetL = 0;    targetR = 0;    }
    if (stage == 1) { targetL = 200;  targetR = 200;  }  // 緩緩加速前進
    if (stage == 2) { targetL = 0;    targetR = 0;    }  // 緩緩停下
    if (stage == 3) { targetL = -200; targetR = -200; }  // 緩緩加速後退
  }
}
```

### 程式 5：用測速碼盤讓兩輪同速

前面四支都是開迴路：程式送出 PWM，但不知道輪子實際轉多快。這一支加上測速碼盤，變成閉迴路。

碼盤是一片有 20 個槽的圓盤，裝在馬達軸上。光遮斷模組一邊發光、一邊收光，碼盤轉動時齒會交替擋住光線，模組的輸出就在高低電位之間跳動。每跳一次，Arduino 的**中斷**就把計數加一。上升與下降都算，一圈是 40 次。

每隔 0.1 秒，程式看這段時間數到幾次，換算成每分鐘轉速，再和目標比較。轉得比目標慢就加大 PWM，比目標快就減小。兩輪各自這樣修正，轉速就會一致，車子就能走直線，上坡或電池變弱時也會自動補償。

```cpp
// 程式 5：測速碼盤 + PI 控制，讓兩輪維持相同轉速（只做前進）
const int ENA = 5, IN1 = 7, IN2 = 8;
const int ENB = 6, IN3 = 9, IN4 = 10;
const bool LEFT_REVERSED = false, RIGHT_REVERSED = false;
const int ENC_L = 2, ENC_R = 3;        // 測速模組的訊號，必須接 D2、D3

const float COUNTS_PER_REV = 40.0;     // 20 格碼盤，上升與下降都計數
const unsigned long SAMPLE_MS = 100;   // 每 0.1 秒計算一次
const int DEAD = 60;                   // 死區，當作 PWM 的起點

float targetRPM = 100.0;               // 目標：輸出軸每分鐘 100 轉
float Kp = 0.8, Ki = 2.0;              // 先用這組，再依實際反應調整
float integL = 0, integR = 0;

volatile unsigned long countL = 0, countR = 0;   // 中斷裡會改的變數要加 volatile
unsigned long lastSample = 0;

void onLeft()  { countL++; }
void onRight() { countR++; }

void setMotor(int en, int inA, int inB, int speed, bool reversed) {
  speed = constrain(speed, -255, 255);
  if (reversed) speed = -speed;
  digitalWrite(inA, speed > 0 ? HIGH : LOW);
  digitalWrite(inB, speed < 0 ? HIGH : LOW);
  analogWrite(en, abs(speed));
}

// 依目標與量測轉速算出 PWM。integ 是這一輪自己的積分累計
int piControl(float target, float measured, float &integ) {
  if (target <= 0) { integ = 0; return 0; }
  float err = target - measured;
  integ += Ki * err * (SAMPLE_MS / 1000.0);
  integ = constrain(integ, -(255 - DEAD), 255 - DEAD);   // 限制積分，避免累積過頭
  float u = DEAD + Kp * err + integ;
  return constrain((int)u, 0, 255);
}

void setup() {
  Serial.begin(9600);
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  pinMode(ENC_L, INPUT_PULLUP);
  pinMode(ENC_R, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(ENC_L), onLeft,  CHANGE);
  attachInterrupt(digitalPinToInterrupt(ENC_R), onRight, CHANGE);
  delay(2000);
  lastSample = millis();
}

void loop() {
  if (millis() - lastSample < SAMPLE_MS) return;
  lastSample += SAMPLE_MS;

  noInterrupts();                      // 讀取時暫停中斷，避免讀到改到一半的數值
  unsigned long cL = countL, cR = countR;
  countL = 0; countR = 0;
  interrupts();

  // 0.1 秒內的計數 → 每分鐘轉速
  float rpmL = cL / COUNTS_PER_REV * (60000.0 / SAMPLE_MS);
  float rpmR = cR / COUNTS_PER_REV * (60000.0 / SAMPLE_MS);

  int pwmL = piControl(targetRPM, rpmL, integL);
  int pwmR = piControl(targetRPM, rpmR, integR);
  setMotor(ENA, IN1, IN2, pwmL, LEFT_REVERSED);
  setMotor(ENB, IN3, IN4, pwmR, RIGHT_REVERSED);

  // 序列繪圖家可以直接畫出這四條線
  Serial.print(rpmL); Serial.print(' ');
  Serial.print(rpmR); Serial.print(' ');
  Serial.print(pwmL); Serial.print(' ');
  Serial.println(pwmR);
}
```

這支程式有三個要知道的限制：

- 這種碼盤只有一路訊號，分不出正轉還是反轉，所以這裡只示範前進。要後退，就由程式自己記住目前的命令方向。
- 解析度不高。0.1 秒內多數一次或少數一次，換算就差 15 rpm，所以畫出來的轉速是階梯狀的。這是正常的。
- `Kp`、`Ki` 要調。先把 `Ki` 設為 0，`Kp` 由小加大，直到反應夠快但還不會忽快忽慢；再把 `Ki` 加回來，讓轉速能確實到達目標。

調整時用 Arduino IDE 的「序列繪圖家」看 `rpmL`、`rpmR` 兩條線，用手輕輕捏住一個輪子，應該會看到它的 PWM 上升、轉速很快回到目標。

---

## 排錯

| 狀況 | 可能原因 | 怎麼檢查 |
|---|---|---|
| 兩顆馬達都不轉 | 電池開關沒開或沒電；沒有共地；PWM 低於死區 | 量 L298N 的 +12V 與 GND 之間有沒有 7 V 以上；確認 Arduino GND 有接到 L298N GND；把 PWM 改成 255 試試 |
| 只有一顆會轉 | 該側的控制線或馬達線鬆脫；腳位編號寫錯 | 把兩顆馬達的線對調。問題跟著馬達走是馬達或它的線；留在同一側是驅動器或控制線 |
| 馬達只會全速，無法調速 | ENA、ENB 的跳線帽沒拔 | 拔掉跳線帽，確認 ENA、ENB 接到 D5、D6 |
| 方向和預期相反 | 馬達線的兩條接反，或左右對稱安裝造成 | 改 `LEFT_REVERSED` 或 `RIGHT_REVERSED`，或對調該馬達的兩條線 |
| 馬達一啟動 Arduino 就重開機 | 電池供電能力不足，啟動瞬間電壓被拉低 | 換充飽的 18650；改用程式 4 的緩啟動；確認沒有用方形 9 V 電池 |
| 馬達發出嗡嗡聲但不轉 | PWM 在死區內；輪子被卡住；電池電壓太低 | 提高 PWM；用手幫它轉一下；量電池電壓 |
| L298N 的散熱片很燙 | 馬達長時間被堵住，或電池電壓太高 | 溫熱是正常的。燙到不能碰就先斷電，檢查輪子是否卡住 |
| 車子走不直 | 兩顆馬達本來就不一樣快 | 程式 3 的 `RIGHT_TRIM` 可以改善；要徹底解決用程式 5 |
| 程式 5 讀到的轉速一直是 0 | 測速模組沒對準碼盤、訊號線沒接到 D2 或 D3 | 用手慢慢轉輪子，看模組上的指示燈有沒有跟著一亮一滅 |
| 程式 5 的轉速忽大忽小、不穩定 | 增益太高；訊號有雜訊造成多算 | 把 `Kp` 減半；確認馬達端子有焊 0.1 µF 電容；訊號線不要和馬達線綁在一起 |
| 上傳程式失敗 | 電池與 USB 同時供電造成干擾 | 關掉電池開關再上傳 |

---

## 名詞

- **差速驅動**：左右兩輪各由一顆馬達驅動，靠兩輪的速度差來轉彎，不需要轉向機構。
- **H 橋**：能讓電流正向或反向流過馬達的電路。一片 L298N 裡有兩組，所以可以控制兩顆馬達。
- **PWM**：快速開關的方波訊號。開的時間比例越高，馬達得到的平均電壓越高。Arduino 用 `analogWrite(腳位, 0–255)` 輸出，只有標示 ~ 的腳位可以用。
- **EN（Enable，致能）**：驅動器上決定「這顆馬達通不通電」的腳位。接 PWM 訊號就能調速。
- **IN（Input，輸入）**：驅動器上決定電流方向的腳位，每顆馬達兩支。
- **跳線帽**：套在兩根排針上、把它們接通的小塑膠塊。L298N 出廠時用它把 ENA、ENB 固定接到 5 V，也就是永遠全速。
- **共地**：把不同電源、不同電路板的 GND 接在一起，讓它們對「0 V 在哪裡」有一致的認定。
- **壓降**：電流流過元件時損失掉的電壓。L298N 約 2 V。
- **啟動死區**：PWM 太小、馬達的力氣贏不了靜摩擦而不會轉的那一段範圍。
- **死區補償**：在程式裡把命令對映到死區以上的範圍，讓任何非零的命令都能讓馬達轉動。
- **滑行**：斷電讓馬達靠慣性自己停下來。
- **煞車**：把馬達兩端短接。轉動中的馬達會發電，這股電流產生反向的力量讓它快速停止。
- **堵轉**：通著電但輪子被卡住不能轉。這時電流最大，TT 馬達可超過 1 A，時間長了馬達與驅動器都會過熱。
- **緩啟動**：讓速度逐步上升而不是瞬間跳到目標，可以減少啟動時的電流衝擊與車身晃動。
- **非阻塞**：程式不停下來等待，而是每次經過時檢查時間到了沒。相對的是用 `delay()` 的阻塞寫法，等待期間什麼都不能做。
- **測速碼盤**：裝在軸上、有一圈等距開槽的圓盤。
- **光遮斷模組**：一邊發紅外光、一邊收光的 U 形感測器。碼盤的齒通過槽時擋住光線，輸出就改變。
- **中斷**：指定的腳位一有變化，Arduino 就立刻暫停手邊的工作去執行一小段程式。用它計數才不會漏掉脈波。Uno 只有 D2、D3 可用。
- **volatile**：C 語言的關鍵字，告訴編譯器「這個變數會在中斷裡被改掉」，每次都要重新讀取它的值。
- **開迴路、閉迴路**：開迴路只送命令、不看結果。閉迴路會量測結果並修正。程式 1 到 4 是開迴路，程式 5 是閉迴路。
- **PI 控制**：閉迴路控制的一種。P（比例）依目前的誤差修正，I（積分）依誤差累積的總量修正，用來消除一直存在的小落差。
- **18650**：直徑 18 mm、長 65 mm 的圓柱形鋰電池，單顆標稱 3.7 V、充飽 4.2 V。短路會起火，務必使用有保護板的電池與電池盒。

---

*本頁的程式尚未在實體電路上測試。馬達的死區、電流與轉速為常見 TT 馬達的典型值，實際請以你手上的零件為準。*
