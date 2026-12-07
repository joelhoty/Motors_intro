# 用 Tinkercad 模擬直流馬達、TT 馬達與舵機

> 本文件與 [tinkercad-b01.html](tinkercad-b01.html) 內容相同。接線圖請開啟該頁面觀看。

還沒拿到零件，或想先確認接線和程式沒問題，可以先在瀏覽器裡用 Tinkercad Circuits 模擬。本頁說明教材裡的零件在 Tinkercad 要換成什麼、怎麼接，並附上可以直接貼上執行的程式。

怎麼讀這一頁：先讀[能練什麼、不能練什麼](#why)，再依你要做的馬達跳到[直流／TT 馬達](#dc)或[舵機](#servo)。換到實體電路之前，一定要讀[模擬不到的事](#limits)。

---

## 模擬能練什麼、不能練什麼

**這一節回答**：Tinkercad 適合拿來做哪些練習？先知道它的強項和盲點，才不會把「模擬會動」誤當成「實體也會動」。

> **重點**：Tinkercad 適合練**接線邏輯**和**程式**，不適合驗證**供電設計**。它會照你的程式讓馬達轉、讓舵機轉到指定角度，但不會模擬電池沒力、Arduino 被拖到重開機這類「電流不夠」的問題。

| 可以放心練 | 模擬不出來，要到實體才學得到 |
|---|---|
| H 橋的 IN1、IN2 高低組合與轉向 | Arduino 5V 腳位電流不夠，舵機一動就重開機 |
| `analogWrite()` 數值與轉速的關係 | L298N 吃掉約 2 V 的壓降 |
| 用示波器看 PWM 波形、用電表量電壓 | 馬達的死區、左右輪轉速不一致 |
| `Servo` 程式庫、電位器控制角度 | 每顆舵機的實際角度範圍都不同，需要校正 |
| `attachInterrupt()` 讀編碼器、計算轉速 | 車輪、摩擦、重量這些機構上的問題 |
| 序列埠監控視窗印出數值除錯 | 接觸不良、杜邦線鬆脫、焊接問題 |

**重點回顧**

- 模擬是用來確認「接法對不對、程式邏輯對不對」。
- 供電能不能撐住、機構會不會卡，一定要在實體電路上驗證。

---

## 教材零件在 Tinkercad 要換成什麼

**這一節回答**：教材用的零件，Tinkercad 的元件庫裡不一定有。哪些有、哪些要換、換了之後差在哪裡？

Tinkercad 的元件面板可以用名稱搜尋，搜尋框輸入英文名稱最準。下表的元件名稱以 Tinkercad 英文介面為準，中文介面的翻譯可能略有不同，搜尋不到時改用英文名稱。

| 教材用的 | Tinkercad 裡用 | 差異與注意 |
|---|---|---|
| Arduino Uno | Arduino Uno R3 | 相同 |
| 直流馬達 | DC Motor | 相同概念，模擬時會轉，可以看轉速 |
| TT 減速馬達 | Hobby Gearmotor | 外型就是黃色的 TT 減速馬達 |
| 帶編碼器的馬達 | DC Motor with Encoder | 可以練 `attachInterrupt()` 與轉速計算。教材 TT 兩輪車用的是碼盤測速模組，每圈脈波數不同 |
| L298N 模組 | **沒有**，改用 L293D 晶片 | 控制邏輯相同（IN1、IN2 決定方向，EN 決定速度），但要自己在麵包板上接，見[下一節](#dc) |
| MG996R 舵機 | **沒有**，改用 Micro Servo | 程式相同。只有 180° 定位版，沒有 360° 連續旋轉版 |
| PCA9685 控制板 | **沒有** | MG996R 講義的程式 6 無法模擬。Tinkercad 也不能自己安裝程式庫 |
| 18650 電池、變壓器 | Power Supply；或 9V、AA 電池 | Power Supply 可以調電壓、設定電流上限，最方便 |
| 三用電表 | Multimeter | 可量電壓、電流、電阻 |
| （實體課通常沒有） | Oscilloscope | 可以直接看 PWM 波形，這是模擬的一大好處 |
| 電位器 10 kΩ | Potentiometer | 相同 |

---

## 開始使用

**這一節回答**：第一次打開 Tinkercad，要點哪裡才能放零件、寫程式、開始模擬？

1. 登入 Tinkercad，進入 **Circuits**，按 **Create new Circuit**（建立新電路）。
2. 在右側元件面板搜尋零件（例如 `Arduino Uno R3`、`L293D`），拖到畫布上。
3. 在零件的接腳上按一下開始拉線，在另一個接腳上按一下結束。**把滑鼠移到接腳上，會顯示腳位名稱**，接線前先確認。
4. 點一下導線可以改顏色。建議照教材的慣例：紅色電源、黑色接地、其他顏色當訊號，之後對照接線圖比較不會亂。
5. 按上方的 **Code**（程式碼），預設是積木模式，把下拉選單改成 **Text**（文字），就能貼上 Arduino 程式。
6. 按 **Start Simulation**（開始模擬）。程式面板下方的 **Serial Monitor**（序列埠監控視窗）可以看到 `Serial.println()` 印出的內容。

**常見誤會**

- 「模擬中改了接線，馬達沒反應」：要先停止模擬，改好接線再重新開始。
- 「貼上程式後還是跑積木的程式」：確認程式碼面板已經切成 Text 模式。

---

## 一步一步：先接一顆，再加第二顆

**這一節回答**：第一次在 Tinkercad 接馬達，要從哪裡開始？直流馬達、TT 馬達、舵機各自怎麼接、怎麼寫程式？先接一顆會動之後，加第二顆要多做什麼？

> **重點**：每種馬達都分兩步：**第 1 步只接一顆**，確認接線和程式都對；**第 2 步再加第二顆**，只多接第二顆專用的線，第一顆的線完全不動。這樣出問題時，就知道一定出在新加的部分。

| 示範 | 零件 | 第 1 步：一顆 | 第 2 步：兩顆 | Arduino 腳位 |
|---|---|---|---|---|
| [A 直流馬達](#step-dc) | DC Motor＋L293D | 正轉加速、停、反轉 | 只轉一顆、同向、一正一反、一快一慢 | D5、D7、D8 → 再加 D6、D9、D10 |
| [B TT 馬達](#step-tt) | Hobby Gearmotor＋L293D | 把 A 的馬達換成 TT | 兩輪車：前進、原地轉 | 同 A |
| [C 舵機角度](#step-servo) | Micro Servo | 轉到 0°、90°、180° | 兩顆鏡像擺動、各自定位 | D9 → 再加 D10 |
| [D 舵機速度](#step-speed) | Micro Servo | 一快一慢地轉 | 兩顆用不同速度同時轉 | 同 C |

A、B 用同一個電路（直流馬達和 TT 馬達只差在零件），C、D 用同一個電路。建議每組各建一個新的 Circuit。腳位和後面的[兩輪車練習](#dc)、[舵機練習](#servo)相同，做完這一節可以直接接著做。

### 示範 A：直流馬達（DC Motor）

**要用的零件**：Arduino Uno R3、Breadboard（麵包板）、L293D、DC Motor 兩顆（第 2 步才用第二顆）、Power Supply（設 6 V）。L293D 的腳位對照見[下一節](#dc)，這裡先照圖接。

**第 1 步：一顆直流馬達。**只用 L293D 的左半邊（1 到 8 號腳）。

> **圖**：示範 A 第 1 步擬真接線圖：L293D 插在麵包板中間凹槽，缺口朝左。16 號腳 VCC1 接 Arduino 5V；8 號腳 VCC2 接下方＋軌，＋軌接 Power Supply 正極；4、5 號腳與 Power Supply 負極、Arduino GND 接下方−軌；1 號腳 EN1 接 D5、2 號腳 IN1 接 D7、7 號腳 IN2 接 D8；3、6 號腳接直流馬達 1。請開啟 [tinkercad-b01.html](tinkercad-b01.html) 觀看。**怎麼看這張圖**：先找麵包板中間凹槽上的 L293D：缺口朝左，下排由左到右是 1 到 8 號腳，上排由右到左是 9 到 16 號腳，晶片上印著號碼。每支腳插在一個直排上，同一直排的 5 個孔是通的，所以線從同一直排的其他孔接出。右上方框列出每條線，Arduino 上的黃圈是要插的孔。

| 從 | 接到 | 說明 |
|---|---|---|
| L293D | 麵包板中間凹槽 | 缺口朝左，下排是 1–8 號腳 |
| Power Supply ＋ | 下方 ＋ 軌 | 先設成 6 V |
| Power Supply −、Arduino GND | 下方 − 軌 | 共地 |
| L293D 8（VCC2） | 下方 ＋ 軌 | 馬達用的電 |
| L293D 4、5（GND） | 下方 − 軌 |   |
| L293D 16（VCC1） | Arduino 5V | 晶片自己用的電，和 VCC2 不要接在一起 |
| L293D 1（EN1）、2（IN1）、7（IN2） | D5、D7、D8 | EN 決定速度，IN1、IN2 決定方向 |
| L293D 3、6（OUT1、OUT2） | 直流馬達 1 的兩端 |   |

**這支程式在做什麼**：`setMotor()` 用一個數字控制馬達：正數正轉、負數反轉、0 停止，大小就是速度。主程式讓馬達從 0 慢慢加速到全速，停一下，再半速反轉。

**應該看到**：馬達轉起來越來越快，停下，再往反方向轉，序列埠印出目前的動作。

```cpp
// 示範 A-1：一顆直流馬達（L293D 左半邊）
const int EN1 = 5, IN1 = 7, IN2 = 8;   // L293D 的 1、2、7 號腳

// speed：-255 ~ 255，正數正轉、負數反轉、0 停止
void setMotor(int speed) {
  speed = constrain(speed, -255, 255);
  if (speed > 0)      { digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);  }
  else if (speed < 0) { digitalWrite(IN1, LOW);  digitalWrite(IN2, HIGH); }
  else                { digitalWrite(IN1, LOW);  digitalWrite(IN2, LOW);  }
  analogWrite(EN1, abs(speed));          // EN 決定速度
}

void setup() {
  Serial.begin(9600);
  pinMode(EN1, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
}

void loop() {
  Serial.println("正轉，慢慢加速");
  for (int s = 0; s <= 255; s += 5) { setMotor(s); delay(40); }
  delay(1000);
  Serial.println("停止");
  setMotor(0);    delay(1000);
  Serial.println("反轉，半速");
  setMotor(-128); delay(2000);
  Serial.println("停止");
  setMotor(0);    delay(1000);
}
```

**第 2 步：加第二顆直流馬達。**第 1 步的線全部保留，只加右半邊（9 到 16 號腳）的線。

> **圖**：示範 A 第 2 步擬真接線圖：在第 1 步的電路上，新加 9 號腳 EN2 接 D6、10 號腳 IN3 接 D9、15 號腳 IN4 接 D10，11、14 號腳接直流馬達 2，12、13 號腳接上方−軌，並用一條線把上下兩條−軌接起來。請開啟 [tinkercad-b01.html](tinkercad-b01.html) 觀看。**怎麼看這張圖**：和第 1 步同一張電路，第 1 步的線全部不動。黃色光暈是新加的線：右半邊的 9、10、15 號腳接到 D6、D9、D10，11、14 號腳接第二顆馬達，12、13 號腳接上方的 − 軌。麵包板上下兩組電源軌內部**不相通**，所以左邊多一條黑線把上下的 − 軌接起來。

| 從 | 接到 | 說明 |
|---|---|---|
| L293D 9（EN2）、10（IN3）、15（IN4） | D6、D9、D10 | 第二顆的速度與方向 |
| L293D 11、14（OUT3、OUT4） | 直流馬達 2 的兩端 |   |
| L293D 12、13（GND） | 上方 − 軌 |   |
| 上方 − 軌 | 下方 − 軌 | 上下兩組電源軌內部不相通，一定要接 |

**這支程式在做什麼**：把 A-1 的 `setMotor()` 改成多收三個參數（EN、IN 兩支腳），同一個函式就能控制任何一顆。`both()` 同時設定兩顆，並印出數值。

**應該看到**：先只有第一顆轉，再只有第二顆轉，接著兩顆同向、一正一反、一快一慢，最後停下。

```cpp
// 示範 A-2：兩顆直流馬達
const int EN1 = 5, IN1 = 7, IN2 = 8;    // 第一顆：L293D 的 1、2、7 號腳
const int EN2 = 6, IN3 = 9, IN4 = 10;   // 第二顆：L293D 的 9、10、15 號腳

// 和 A-1 一樣，只是把腳位改成參數，同一個函式就能控制任何一顆
void setMotor(int en, int inA, int inB, int speed) {
  speed = constrain(speed, -255, 255);
  if (speed > 0)      { digitalWrite(inA, HIGH); digitalWrite(inB, LOW);  }
  else if (speed < 0) { digitalWrite(inA, LOW);  digitalWrite(inB, HIGH); }
  else                { digitalWrite(inA, LOW);  digitalWrite(inB, LOW);  }
  analogWrite(en, abs(speed));
}

void both(const char *name, int m1, int m2, int ms) {
  Serial.print(name); Serial.print("  馬達1="); Serial.print(m1);
  Serial.print("  馬達2="); Serial.println(m2);
  setMotor(EN1, IN1, IN2, m1);
  setMotor(EN2, IN3, IN4, m2);
  delay(ms);
}

void setup() {
  Serial.begin(9600);
  pinMode(EN1, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(EN2, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
}

void loop() {
  both("只轉第一顆",  200,    0, 2000);
  both("只轉第二顆",    0,  200, 2000);
  both("兩顆同向",    200,  200, 2000);
  both("一正一反",    200, -200, 2000);
  both("一快一慢",    255,  100, 2000);
  both("停止",          0,    0, 1500);
}
```

### 示範 B：TT 馬達（Hobby Gearmotor）

Tinkercad 的 Hobby Gearmotor 就是 TT 減速馬達：裡面是一顆同樣的直流馬達，加上一組減速齒輪，所以輸出軸轉得比較慢、力氣比較大。在電路上它和 DC Motor 完全一樣，接法、程式都直接沿用示範 A。

**第 1 步：一顆 TT 馬達。**把示範 A 第 1 步的 DC Motor 刪掉，換成一顆 Hobby Gearmotor，兩支腳一樣接 L293D 的 3、6 號腳，執行 A-1 程式。比較看看兩種馬達在模擬畫面上的轉動有什麼不同。

**第 2 步：加第二顆，變成兩輪車。**照示範 A 第 2 步的接法，第二顆 Hobby Gearmotor 接 11、14 號腳。兩顆 TT 馬達一左一右，就是 TT 兩輪車的驅動部分。

> **圖**：示範 B 第 2 步擬真接線圖：接法和示範 A 第 2 步相同，兩顆直流馬達換成兩顆 Hobby Gearmotor（TT 馬達）。請開啟 [tinkercad-b01.html](tinkercad-b01.html) 觀看。**怎麼看這張圖**：接線和示範 A 第 2 步完全相同，只是兩顆馬達換成 TT 馬達。TT 馬達 1 當左輪、TT 馬達 2 當右輪。

**這支程式在做什麼**：函式和 A-2 相同，只是用「左輪、右輪」來想：兩輪同向是前進，一正一反是原地轉。

**應該看到**：兩顆同向轉 → 停 → 一正一反 → 反過來 → 停。加上向左畫弧、後退的完整版本，就是下一節的[練習 1](#dc)。

```cpp
// 示範 B-2：兩顆 TT 馬達＝兩輪車（接線同示範 A 第 2 步）
const int ENA = 5, IN1 = 7, IN2 = 8;    // 左輪
const int ENB = 6, IN3 = 9, IN4 = 10;   // 右輪

void setMotor(int en, int inA, int inB, int speed) {
  speed = constrain(speed, -255, 255);
  if (speed > 0)      { digitalWrite(inA, HIGH); digitalWrite(inB, LOW);  }
  else if (speed < 0) { digitalWrite(inA, LOW);  digitalWrite(inB, HIGH); }
  else                { digitalWrite(inA, LOW);  digitalWrite(inB, LOW);  }
  analogWrite(en, abs(speed));
}

void drive(const char *name, int left, int right, int ms) {
  Serial.println(name);
  setMotor(ENA, IN1, IN2, left);
  setMotor(ENB, IN3, IN4, right);
  delay(ms);
}

void setup() {
  Serial.begin(9600);
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
}

void loop() {
  drive("前進",      180,  180, 2000);
  drive("停止",        0,    0, 1000);
  drive("原地左轉", -160,  160, 1500);
  drive("原地右轉",  160, -160, 1500);
  drive("停止",        0,    0, 1500);
}
```

### 示範 C：舵機角度（Micro Servo）

**要用的零件**：Arduino Uno R3、Breadboard、Micro Servo 兩顆（第 2 步才用第二顆）、Power Supply（設 5 V）。

**第 1 步：一顆舵機。**舵機的電由 Power Supply 經過麵包板電源軌供應，Arduino 只送訊號。

> **圖**：示範 C 第 1 步擬真接線圖：Power Supply 設 5 V，正負極接麵包板＋軌與−軌；舵機 1 紅線接＋軌、棕線接−軌、橘線接 Arduino ~9；Arduino GND 接−軌。請開啟 [tinkercad-b01.html](tinkercad-b01.html) 觀看。**怎麼看這張圖**：舵機的三條線先插進 Power Supply 供電的麵包板電源軌：紅線接 ＋ 軌、棕線接 − 軌；只有橘色訊號線接到 Arduino 的 ~9。Arduino 的 GND 也接到 − 軌，讓訊號有共同的零點。

| 從 | 接到 | 說明 |
|---|---|---|
| Power Supply ＋、− | 麵包板 ＋ 軌、− 軌 | 先設成 5 V |
| Arduino GND | − 軌 | 共地 |
| 舵機 1 紅線、棕線 | ＋ 軌、− 軌 | 不接 Arduino 的 5V |
| 舵機 1 橘線 | D9（~9） | 程式寫 `attach(9)` |

**這支程式在做什麼**：`write(角度)` 只是告訴舵機「去這個角度」，舵機內部會自己用最快的速度轉過去並停住。程式依序給 0°、90°、180°、90°，每個角度停 1 秒。

**應該看到**：擺臂在三個位置之間跳動，序列埠印出角度。

```cpp
// 示範 C-1：一顆舵機轉到指定角度
#include <Servo.h>

Servo s1;
const int ANGLES[] = {0, 90, 180, 90};   // 依序轉到這些角度

void setup() {
  Serial.begin(9600);
  s1.attach(9);                          // 橘線接 ~9
}

void loop() {
  for (int i = 0; i < 4; i++) {
    Serial.print("角度 "); Serial.println(ANGLES[i]);
    s1.write(ANGLES[i]);                 // 只給目標，舵機自己轉過去並停住
    delay(1000);
  }
}
```

**第 2 步：加第二顆舵機。**第二顆的紅、棕線一樣插電源軌，橘線接 D10（~10）。

> **圖**：示範 C 第 2 步擬真接線圖：在第 1 步的電路上，新加舵機 2：紅線接＋軌、棕線接−軌、橘線接 Arduino ~10。請開啟 [tinkercad-b01.html](tinkercad-b01.html) 觀看。**怎麼看這張圖**：第 1 步的線不動，第二顆舵機的紅、棕線一樣插電源軌，橘線接 ~10（黃色光暈）。兩顆舵機共用同一個 Power Supply，所以電源要撐得住兩顆一起動。

| 從 | 接到 | 說明 |
|---|---|---|
| 舵機 2 紅線、棕線 | ＋ 軌、− 軌 | 和舵機 1 共用電源 |
| 舵機 2 橘線 | D10（~10） | 程式寫 `attach(10)` |

**這支程式在做什麼**：每顆舵機各有一個 `Servo` 物件。先讓兩顆鏡像擺動（一顆 a 度、另一顆 180 − a 度），再讓兩顆各自轉到不同角度。

**應該看到**：兩支擺臂像兩扇門一樣同時打開、關上，接著停在 30° 和 120°。

注意：`Servo` 程式庫在 Uno 上會佔用一個計時器，用了它之後，D9、D10 就不能再用 `analogWrite()` 調速。所以舵機接 D9、D10，直流馬達的 EN 用 D5、D6。

```cpp
// 示範 C-2：兩顆舵機
#include <Servo.h>

Servo s1, s2;

void setup() {
  Serial.begin(9600);
  s1.attach(9);                          // 舵機 1：橘線接 ~9
  s2.attach(10);                         // 舵機 2：橘線接 ~10
}

void loop() {
  // 1. 鏡像：一顆轉到 a 度，另一顆轉到 180 - a 度，像兩扇門同時開關
  for (int a = 0; a <= 180; a += 45) {
    Serial.print("舵機1="); Serial.print(a);
    Serial.print("  舵機2="); Serial.println(180 - a);
    s1.write(a);
    s2.write(180 - a);
    delay(800);
  }
  // 2. 各自獨立：兩顆轉到不同的角度
  Serial.println("舵機1=30  舵機2=120");
  s1.write(30);  s2.write(120);  delay(1500);
}
```

### 示範 D：舵機速度

> **重點**：舵機沒有「速度」這個命令：`write()` 一給新角度，它就用最快的速度衝過去。要讓它慢慢轉，就把一次大的轉動拆成很多個 1° 的小步，每步之間等一下：**每步等得越久，轉得越慢**。

**第 1 步：一顆舵機變速。**接線同示範 C 第 1 步。

**這支程式在做什麼**：`moveSlow(目標, 每度毫秒)` 每次只轉 1°，再等指定的毫秒數。算一次：每度 5 ms，轉 180° 約 180 × 5 = 900 ms；每度 20 ms 約 3.6 秒。

**應該看到**：擺臂快速轉到 180°，再慢慢轉回 0°。如果「快」那一段看起來沒有更快，是因為已經到了舵機本身的最高速度，等待時間再短也不會更快。

```cpp
// 示範 D-1：控制一顆舵機的轉動速度
#include <Servo.h>

Servo s1;
int pos = 0;                             // 現在的角度

// 一次只轉 1°，每轉 1° 等 msPerDeg 毫秒；等得越久轉得越慢
void moveSlow(int target, int msPerDeg) {
  while (pos != target) {
    pos += (target > pos) ? 1 : -1;
    s1.write(pos);
    delay(msPerDeg);
  }
}

void setup() {
  Serial.begin(9600);
  s1.attach(9);
  s1.write(pos);
  delay(500);
}

void loop() {
  Serial.println("快：每度 5 ms，180° 約 0.9 秒");
  moveSlow(180, 5);
  delay(500);
  Serial.println("慢：每度 20 ms，180° 約 3.6 秒");
  moveSlow(0, 20);
  delay(500);
}
```

**第 2 步：兩顆舵機用不同速度同時轉。**接線同示範 C 第 2 步。

如果直接呼叫兩次 `moveSlow()`，兩顆只會輪流轉，因為 `delay()` 等待的時候整個程式都停住。改用 `millis()`（開機到現在的毫秒數）：每次 `loop()` 都檢查每一顆「離上一步過了多久」，時間到的那一顆才走 1°，然後馬上去檢查下一顆，程式從不停下來等。

**應該看到**：兩顆從 0° 同時出發。舵機 1 每度 10 ms，約 1.8 秒走完 180°；舵機 2 每度 30 ms，約 5.4 秒。舵機 1 來回擺了大約三趟，舵機 2 才走完一趟，序列埠印出每次掉頭。實體舵機的版本見 [MG996R 講義的程式 4](mg996r-servo-b01.html#code)。

```cpp
// 示範 D-2：兩顆舵機用不同速度同時轉
#include <Servo.h>

Servo sv[2];
const int PIN[2]        = {9, 10};
const int MS_PER_DEG[2] = {10, 30};      // 舵機 1 每度 10 ms（快），舵機 2 每度 30 ms（慢）
int pos[2]    = {0, 0};                  // 現在的角度
int target[2] = {180, 180};              // 要去的角度
unsigned long last[2] = {0, 0};          // 上一次走一步的時間

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 2; i++) {
    sv[i].attach(PIN[i]);
    sv[i].write(pos[i]);
  }
}

void loop() {
  unsigned long now = millis();
  for (int i = 0; i < 2; i++) {
    if (now - last[i] < (unsigned long)MS_PER_DEG[i]) continue;  // 這顆還沒到時間
    last[i] = now;
    if (pos[i] == target[i]) {                                   // 到終點就掉頭
      target[i] = (target[i] == 180) ? 0 : 180;
      Serial.print("舵機"); Serial.print(i + 1);
      Serial.print(" 掉頭，下一個目標 "); Serial.println(target[i]);
    }
    pos[i] += (target[i] > pos[i]) ? 1 : -1;
    sv[i].write(pos[i]);
  }
}
```

**重點回顧**

- 先接一顆、確認會動，再加第二顆；第二顆只加新的線，第一顆的線不動。
- 直流馬達和 TT 馬達的接法、程式相同；L293D 左半邊控制第一顆，右半邊控制第二顆。麵包板上下兩組電源軌要用線接起來。
- 舵機的電來自 Power Supply，Arduino 只送訊號；第二顆舵機只多一條訊號線。
- 舵機速度靠「每次 1°、每步等一下」；兩顆不同速度要用 `millis()`，不能用 `delay()`。

---

## 直流馬達與 TT 馬達：用 L293D 代替 L298N

**這一節回答**：Tinkercad 沒有 L298N 模組，要怎麼照教材的接法和程式來練習？答案是改用 L293D 晶片，它的控制方法和 L298N 一樣。

> **重點**：L293D 和 L298N 都是「雙 H 橋」：一顆晶片可以控制兩顆馬達，每顆馬達用兩支 IN 決定方向、一支 EN 決定速度。只要腳位對應好，TT 兩輪車的程式不用改就能跑。

差別在於 L298N 模組已經把晶片、端子和穩壓都焊好了，L293D 只是一顆 16 支腳的晶片，要自己插在麵包板上，把每一支腳接到對的地方。所以第一步是認識它的腳位。

### L293D 的腳位，和 L298N 怎麼對應

> **圖**：L293D 晶片 16 支腳位與 L298N 模組端子、Arduino 腳位的對應圖。請開啟 [tinkercad-b01.html](tinkercad-b01.html) 觀看。**怎麼看這張圖**：先找晶片上方的半圓缺口，缺口朝上時，左上角（有小圓點）是 1 號腳，左邊由上往下是 1 到 8，右邊由下往上是 9 到 16。每支腳旁邊先寫 L293D 的腳位名稱，再寫「它相當於 L298N 的哪個端子 ｜ 要接到哪裡」。Arduino 腳位和 [TT 馬達講義](tt-motor-b01.html#wiring)完全相同。

L293D 有兩支電源腳，和 L298N 的觀念一樣要分清楚：

- **VCC1（16 號腳）**：給晶片內部的邏輯電路用，接 Arduino 的 5V。耗電很小。
- **VCC2（8 號腳）**：給馬達的電力，接外接電源。相當於 L298N 的 12V 端子。

### 兩輪車接線

下圖是用 L293D 模擬 TT 兩輪車的完整接法。為了看得清楚，畫成線路圖，在 Tinkercad 裡實際是把晶片插在麵包板中間的凹槽上，左右兩排腳各自接出去。

> **圖**：Tinkercad 兩輪車接線圖：Power Supply 接 L293D 的 VCC2，Arduino 5V 接 VCC1，D5、D7、D8、D6、D9、D10 接 L293D 的控制腳，OUT1 到 OUT4 接兩顆 Hobby Gearmotor，全部共地。請開啟 [tinkercad-b01.html](tinkercad-b01.html) 觀看。**怎麼看這張圖**：中間六條藍線是控制訊號，左右兩端的編號一一對應，照著拉就好。上方兩條是電源：紅線是馬達用的電，橘線是晶片自己用的 5V，**兩條不要接在一起**。最下面的黑線把 L293D 的接地接回 Arduino，Power Supply 的負極也接到 Arduino GND，三者共地。

| 步驟 | 從 | 接到 | 說明 |
|---|---|---|---|
| 1 | L293D | 麵包板中間凹槽 | 缺口朝向麵包板的一端，左右兩排腳分在凹槽兩側 |
| 2 | L293D 4、5、12、13 | 麵包板負極軌 | 四支 GND 都要接 |
| 3 | Arduino GND | 麵包板負極軌 |   |
| 4 | Power Supply − | 麵包板負極軌 | 共地 |
| 5 | Power Supply ＋ | L293D 8（VCC2） | 馬達電力 |
| 6 | Arduino 5V | L293D 16（VCC1） | 晶片邏輯電源 |
| 7 | Arduino D5、D7、D8 | L293D 1、2、7 | 左馬達的 EN、IN1、IN2 |
| 8 | Arduino D6、D9、D10 | L293D 9、10、15 | 右馬達的 EN、IN3、IN4 |
| 9 | L293D 3、6 | 左輪馬達兩端 | OUT1、OUT2 |
| 10 | L293D 11、14 | 右輪馬達兩端 | OUT3、OUT4 |

Power Supply 設成 6 V，是因為 TT 馬達的常見額定電壓是 3–6 V（典型值）。實體電路用 7.4 V 電池，是因為 L298N 會吃掉約 2 V；模擬裡的 L293D 壓降不一定和實體相同，可以在模擬中用 Multimeter 量 OUT1 和 OUT2 之間的電壓看看。

### 練習 1：兩輪車的基本動作

**這支程式在做什麼**：就是 [TT 馬達講義的程式 2](tt-motor-b01.html#code)，腳位完全相同，只多加了 `Serial.println()`，讓你在序列埠監控視窗看到現在執行到哪個動作，對照兩顆馬達的轉向。

**應該看到**：兩顆馬達同向轉 → 停 → 反向轉 → 停 → 一正一反 → 反過來 → 一慢一快 → 停，同時序列埠印出動作名稱。

```cpp
// Tinkercad 練習 1：兩輪車的基本動作（腳位同 TT 馬達講義）
const int ENA = 5, IN1 = 7, IN2 = 8;    // 左馬達：L293D 的 1、2、7 號腳
const int ENB = 6, IN3 = 9, IN4 = 10;   // 右馬達：L293D 的 9、10、15 號腳

// speed：-255 ~ 255，正數前進、負數後退、0 停止
void setMotor(int en, int inA, int inB, int speed) {
  speed = constrain(speed, -255, 255);
  if (speed > 0)      { digitalWrite(inA, HIGH); digitalWrite(inB, LOW);  }
  else if (speed < 0) { digitalWrite(inA, LOW);  digitalWrite(inB, HIGH); }
  else                { digitalWrite(inA, LOW);  digitalWrite(inB, LOW);  }
  analogWrite(en, abs(speed));
}

void drive(int left, int right) {
  setMotor(ENA, IN1, IN2, left);
  setMotor(ENB, IN3, IN4, right);
}

void step(const char *name, int left, int right, int ms) {
  Serial.print(name); Serial.print("  左="); Serial.print(left);
  Serial.print("  右="); Serial.println(right);
  drive(left, right);
  delay(ms);
}

void setup() {
  Serial.begin(9600);
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
}

void loop() {
  step("前進",     180,  180, 2000);
  step("停止",       0,    0, 1000);
  step("後退",    -180, -180, 2000);
  step("停止",       0,    0, 1000);
  step("原地左轉", -160,  160, 1500);
  step("原地右轉",  160, -160, 1500);
  step("向左畫弧",  100,  200, 2000);
  step("停止",       0,    0, 2000);
}
```

**看不到該怎麼辦**：

- 兩顆馬達都不轉：先檢查 VCC2（8 號腳）有沒有接 Power Supply、Power Supply 有沒有打開；再檢查 VCC1（16 號腳）有沒有接 5V。
- 只有一顆會轉：檢查不轉那一側的 EN 腳（1 號或 9 號）有沒有接到 D5 或 D6。EN 沒接，那一半的 H 橋就不會動作。
- 方向和預期相反：模擬裡馬達沒有「裝在車子左右兩側」的問題，轉向只取決於 OUT 兩條線的接法。對調那顆馬達的兩條線即可。

### 練習 2：用示波器看 PWM，對照轉速

**這支程式在做什麼**：讓左馬達的 `analogWrite()` 數值依序變成 0、64、128、191、255，每個停 3 秒。把 Oscilloscope 的探棒接在 L293D 的 1 號腳（EN1,2，也就是 D5），另一端接 GND，就能看到 PWM 波形的「高電位佔比」一格一格變寬。

**應該看到**：數值 64 時高電位約佔 25%，128 約 50%，191 約 75%，255 時整條都是高電位。馬達轉速跟著變快。這就是 [直流馬達講義](dc-motor-b01.html#drive)說的「PWM 用開關的快慢比例調整平均電壓」。

```cpp
// Tinkercad 練習 2：PWM 數值與轉速
const int ENA = 5, IN1 = 7, IN2 = 8;
const int LEVELS[] = {0, 64, 128, 191, 255};

void setup() {
  Serial.begin(9600);
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  digitalWrite(IN1, HIGH);   // 方向固定為正轉
  digitalWrite(IN2, LOW);
}

void loop() {
  for (int i = 0; i < 5; i++) {
    analogWrite(ENA, LEVELS[i]);
    Serial.print("analogWrite = "); Serial.print(LEVELS[i]);
    Serial.print("  佔空比約 "); Serial.print(LEVELS[i] * 100L / 255); Serial.println("%");
    delay(3000);
  }
}
```

示波器的時間刻度如果太大，波形會擠成一團。Uno 的 D5 PWM 頻率約 980 Hz（典型值），一個週期約 1 毫秒，把示波器的時間刻度調到每格約 1 毫秒附近比較好看。

**重點回顧**

- Tinkercad 沒有 L298N，用 L293D 晶片代替，控制邏輯和程式都一樣。
- VCC1（16 號腳）接 Arduino 5V，VCC2（8 號腳）接馬達電源，四支 GND 都要接。
- 示波器接在 EN 腳，可以親眼看到 `analogWrite()` 的數值如何改變 PWM 波形。

---

## 編碼器馬達：練習測轉速

**這一節回答**：TT 講義程式 5 要用測速碼盤讓兩輪同速，Tinkercad 沒有碼盤模組，要怎麼練習「讀脈波、算轉速」？

改用 **DC Motor with Encoder**。它是一顆直流馬達加上編碼器，轉動時編碼器會輸出脈波，馬達轉得越快，每秒的脈波越多。程式用 `attachInterrupt()` 數脈波，就能算出轉速。

接法：馬達的兩條電源線接 L293D 的 OUT1、OUT2（取代左輪）；編碼器的電源接 5V、接地接 GND；編碼器的 A 相輸出接 Arduino **D2**。把滑鼠移到元件接腳上可以看到各腳的名稱。Uno 只有 D2、D3 能用 `attachInterrupt()`，所以一定要接這兩支其中一支。

### 練習 3：數脈波，算出每圈幾個脈波

**這支程式在做什麼**：馬達以固定速度轉，程式每秒印出這一秒數到幾個脈波。

不同編碼器每轉一圈的脈波數不同，這個數字要自己量。方法是：模擬執行時，Tinkercad 會在馬達旁顯示轉速（rpm），用下面的公式換算：

> **重點**：每圈脈波數 ＝ 每秒脈波數 ÷（rpm ÷ 60）

例如序列埠印出每秒 400 個脈波，馬達旁顯示 120 rpm（每秒 2 圈），每圈就是 400 ÷ 2 ＝ 200 個脈波。量到之後，就能反過來用脈波數算轉速，這正是 TT 講義程式 5 的做法。

```cpp
// Tinkercad 練習 3：數編碼器脈波
const int ENA = 5, IN1 = 7, IN2 = 8;
const int ENC_A = 2;                 // 編碼器 A 相，必須接 D2 或 D3

volatile long pulses = 0;            // 在中斷裡改變的變數要加 volatile
void onPulse() { pulses++; }         // 每個上升緣執行一次

void setup() {
  Serial.begin(9600);
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENC_A, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(ENC_A), onPulse, RISING);
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
  analogWrite(ENA, 180);             // 固定速度
}

void loop() {
  noInterrupts();                    // 讀取與歸零時暫停中斷，避免讀到一半被改
  long n = pulses;
  pulses = 0;
  interrupts();
  Serial.print("每秒脈波數 = ");
  Serial.println(n);
  delay(1000);
}
```

**看不到該怎麼辦**：一直印出 0，先確認 A 相接的是 D2，再確認編碼器的電源與接地有接。數字跳動很大，是因為模擬速度跟不上真實時間，見[排錯](#debug)。

---

## 舵機：用 Micro Servo 代替 MG996R

**這一節回答**：MG996R 講義的程式能不能在 Tinkercad 跑？接法要注意什麼？

> **重點**：Micro Servo 的三條線和 MG996R 一樣是棕（接地）、紅（電源）、橘（訊號），`Servo` 程式庫也能直接用，所以 MG996R 講義的程式 1 到 5 都能照跑。

要特別注意的是供電。在 Tinkercad 裡，就算把舵機的紅線接到 Arduino 的 5V，舵機也會正常轉動，因為模擬不會計算 Arduino 5V 腳位能供應多少電流。但實體的 MG996R 這樣接，Arduino 會被拖到重開機（原因見 [MG996R 講義的供電一節](mg996r-servo-b01.html#power)）。

所以建議在模擬裡也照實體的接法：舵機紅線接 Power Supply，負極和 Arduino 共地。這樣模擬時養成的習慣，換到實體就不會出錯。

> **圖**：Tinkercad 舵機與電位器的擬真接線圖：Power Supply 設 5 V，＋、− 接麵包板上方的＋軌與−軌；Micro Servo 的紅線接＋軌、棕線接−軌、橘線接 Arduino 上排的 ~9；Arduino 下排 POWER 區的 GND 接−軌（共地）；電位器插在麵包板第 12、14、16 直排，左腳接 Arduino 5V、中腳接 ANALOG IN 區的 A0、右腳接−軌。請開啟 [tinkercad-b01.html](tinkercad-b01.html) 觀看。**怎麼看這張圖**：先找麵包板最上面的兩條橫排：紅線那排是 ＋ 軌，藍線那排是 − 軌，整排是通的。Power Supply 的 ＋、− 和舵機的紅、棕線都接在這兩排，Arduino 的 GND 也接到 − 軌，所以全部共地。再看 Arduino：上排是數位腳，橘線插在印著 `~9` 的孔；下排左邊是 POWER 區，右邊是 ANALOG IN 區，黃圈是要插的孔。電位器的三支腳插在第 12、14、16 直排，同一直排的 a–e 五個孔是通的，所以從 a 排拉線就接到那支腳。Arduino 的 5V 只接電位器，不接舵機。零件外觀依 Tinkercad 元件略為簡化；把滑鼠移到 Tinkercad 零件的腳上會顯示腳的名稱，以畫面上的名稱為準。

### 練習 4：用旋鈕控制舵機角度

**這支程式在做什麼**：讀電位器（0–1023），換算成角度（0–180），送給舵機，並印出數值。這是 MG996R 講義程式 3 的簡化版，沒有校正與濾波，因為模擬裡的舵機範圍是理想的，讀值也沒有雜訊。

**應該看到**：模擬執行中，點電位器並拖曳旋鈕，舵機擺臂跟著轉，序列埠印出讀值和角度。

```cpp
// Tinkercad 練習 4：電位器控制舵機
#include <Servo.h>

const int SERVO_PIN = 9;
const int POT_PIN = A0;
Servo servo;

void setup() {
  Serial.begin(9600);
  servo.attach(SERVO_PIN);
}

void loop() {
  int raw = analogRead(POT_PIN);           // 0–1023
  int angle = map(raw, 0, 1023, 0, 180);   // 換算成 0–180 度
  servo.write(angle);
  Serial.print("讀值 = "); Serial.print(raw);
  Serial.print("  角度 = "); Serial.println(angle);
  delay(50);
}
```

MG996R 講義的程式 4（速度控制）、程式 5（平滑運動）也可以直接貼上，用來觀察「拆成小步」和「緩動曲線」的效果。程式 2（校正）在模擬裡意義不大，模擬舵機不會撞到機械擋塊。程式 6 需要 PCA9685，程式 7 需要連續旋轉舵機，這兩支無法模擬。

**常見誤會**

- 「模擬裡舵機接 Arduino 5V 也能動，所以實體也可以」：不行。模擬不計算電流能力，MG996R 啟動瞬間超過 2 A，Arduino 5V 供應不了。
- 「模擬裡角度很準，實體應該也一樣」：實體舵機每顆範圍都不同，要用 MG996R 講義的程式 2 校正。

---

## 模擬不到的事

**這一節回答**：模擬完全正常，換到實體卻出問題，通常是哪些地方？

| 項目 | Tinkercad 裡 | 實體電路 | 對應講義 |
|---|---|---|---|
| 電源能力 | 電池、Arduino 5V 不會沒力 | 舵機、馬達啟動時抽大電流，電壓被拉低，Arduino 重開機 | [MG996R 供電](mg996r-servo-b01.html#power) |
| 驅動器壓降 | L293D 的壓降不一定和實體相同 | L298N 吃掉約 2 V，所以要用 7.4 V 電池 | [TT 電源](tt-motor-b01.html#power) |
| 死區 | 給一點 PWM 馬達就轉 | PWM 太小時馬達只會嗡嗡叫不轉，要補償 | [TT 程式 3](tt-motor-b01.html#code) |
| 左右輪差異 | 兩顆馬達一模一樣 | 同樣 PWM，兩輪轉速不同，車子會偏 | [TT 程式 3、5](tt-motor-b01.html#code) |
| 舵機範圍 | 理想的 0–180° | 每顆不同，超出範圍會頂住擋塊發熱 | [MG996R 程式 2](mg996r-servo-b01.html#code) |
| 時間 | 電路複雜時模擬比真實時間慢 | 依真實時間執行 | — |
| 損壞 | 部分元件超出規格會顯示警告 | 接反、短路會真的燒掉零件 | — |

---

## 從模擬換到實體

**這一節回答**：模擬做完了，要接實體電路時，哪些東西可以直接沿用、哪些要改？

| 項目 | 沿用或修改 |
|---|---|
| 程式 | 直接沿用。腳位和 TT、MG996R 講義相同 |
| L293D → L298N | L293D 的 1、2、7、9、10、15 號腳，換成 L298N 的 ENA、IN1、IN2、ENB、IN3、IN4，接到同樣的 Arduino 腳位。L298N 的 ENA、ENB 要拔掉跳線帽才接得上 D5、D6 |
| 電源 | Power Supply 換成 2 節 18650 串聯（7.4 V），接 L298N 的 12V 端子；舵機改用 5–6 V、至少 3 A 的電源 |
| Micro Servo → MG996R | 接線相同，加上 470–1000 µF 電容；用程式 2 校正範圍 |
| 要新增的步驟 | 量死區並補償、校正左右輪、確認共地、通電前用電表檢查電壓與極性 |

**重點回顧**

- 先在 Tinkercad 練接線和程式邏輯：H 橋轉向、PWM 調速、舵機角度、編碼器計數。
- 用示波器和電表觀察訊號，把講義裡的波形圖「看到」。
- 換到實體時，重點放在模擬不到的部分：供電、共地、電容、死區、校正。

---

## 排錯

**這一節回答**：Tinkercad 裡常見的問題和解法。

| 狀況 | 可能原因 | 怎麼處理 |
|---|---|---|
| 按下開始模擬，什麼都沒動 | 程式編譯錯誤；程式碼面板還在積木模式 | 看程式碼面板下方有沒有錯誤訊息；確認已切到 Text 模式 |
| 程式編譯錯誤：找不到程式庫 | Tinkercad 只支援內建的少數程式庫，不能自己安裝 | `Servo` 可以用；PCA9685 用的 Adafruit 程式庫不支援 |
| L293D 接的馬達都不轉 | VCC1 或 VCC2 沒接；Power Supply 沒打開；GND 沒接 | 用 Multimeter 量 8 號腳和 16 號腳對 GND 的電壓 |
| 只有一顆馬達會轉 | 不轉那一側的 EN 腳沒接 | 檢查 1 號腳接 D5、9 號腳接 D6 |
| 接線看起來有接，其實沒連上 | 導線端點落在接腳旁邊，沒有接到接腳上 | 點導線端點，確認接腳有亮起；或把滑鼠移到接腳上看名稱 |
| 模擬很慢、時間不準 | 電路或程式太複雜，模擬跑不上真實時間 | 減少 `Serial.print()` 次數；移除用不到的元件 |
| 編碼器每秒脈波數一直是 0 | A 相沒接 D2 或 D3；編碼器沒供電 | 確認接腳名稱；編碼器的電源接 5V、接地接 GND |

---

## 名詞

- **Tinkercad Circuits**：在瀏覽器裡用的電路模擬工具，可以放 Arduino、馬達、感測器並執行 Arduino 程式。
- **L293D**：一顆 16 支腳的雙 H 橋晶片，一顆可控制兩顆小型直流馬達。控制方法和 L298N 相同。
- **VCC1、VCC2**：L293D 的兩支電源腳。VCC1 給晶片邏輯電路（接 5V），VCC2 給馬達（接外接電源）。
- **Hobby Gearmotor**：Tinkercad 裡的黃色減速馬達，相當於 TT 馬達。
- **Power Supply**：Tinkercad 裡可以調整電壓與電流上限的電源供應器。
- **Oscilloscope（示波器）**：把電壓隨時間的變化畫成波形的儀器，用來看 PWM 最直接。
- **Multimeter（三用電表）**：量電壓、電流、電阻的儀器。
- **序列埠監控視窗**：顯示 Arduino 用 `Serial.print()` 送出的文字，用來除錯。
- **中斷**：某支腳位的電位一變化，Arduino 就暫停手上的工作去執行指定的函式。用來數編碼器的脈波，不會漏掉。
- **每圈脈波數**：編碼器每轉一圈輸出幾個脈波，用來把脈波數換算成轉速。

---

*本頁的程式尚未在 Tinkercad 實際執行測試。Tinkercad 的元件名稱、介面文字與功能可能隨版本更新而改變，請以實際畫面為準；文中的電壓、頻率為典型值。 / 本頁為 b01 版，是新增的講義，沒有對應的原版。*
