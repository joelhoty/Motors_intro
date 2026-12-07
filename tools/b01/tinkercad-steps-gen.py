# 在 tinkercad-b01.html 加入「一步一步：先接一顆，再加第二顆」一節（直流、TT、舵機角度、舵機速度）。
# 用法：python -I gen_tksteps.py tinkercad-b01.html
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
NL = '\r\n'

GLOW = '#ffd34d'
C = dict(red='#c5352d', blk='#1b1b1d', org='#e08a2c', en1='#d6b21f', in1='#2f9e5b', in2='#2f6fb5',
         en2='#e86aa6', in3='#7b4fb5', in4='#8a8f96', mot='#227a4a', brn='#6b4423')

class SVG:
    def __init__(self): self.g = []
    def a(self, x): self.g.append(x)
    def wire(self, d, col, new=False, w=4.5):
        if new: self.a(f'<path d="{d}" fill="none" stroke="{GLOW}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" opacity=".6"/>')
        self.a(f'<path class="jw" d="{d}" stroke="{col}" style="stroke-width:{w};stroke-linejoin:round"/>')
    def lb(self, x, y, t, col='#17212b', anchor='start'):
        self.a(f'<text class="lb" x="{x}" y="{y}" text-anchor="{anchor}" style="fill:{col}">{t}</text>')
    def out(self): return ''.join(self.g)

def uno(v, x0, y0):
    """Arduino Uno，數位排針在上。回傳 (上排孔座標, 下排孔座標)。"""
    w, h = 480, 210
    v.a(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="10" fill="#1d7a9c"/>')
    v.a(f'<rect x="{x0-16}" y="{y0+34}" width="56" height="46" rx="3" fill="#c9ccd1" stroke="#8a8f96"/><rect x="{x0-10}" y="{y0+140}" width="48" height="40" rx="3" fill="#1b1b1d"/>')
    v.a(f'<rect x="{x0+250}" y="{y0+112}" width="170" height="28" rx="3" fill="#1b1b1d"/><text class="w" x="{x0+335}" y="{y0+130}" text-anchor="middle">ATmega328P</text>')
    v.a(f'<text class="wb" x="{x0+62}" y="{y0+120}">UNO</text><text class="w" x="{x0+62}" y="{y0+136}">ARDUINO</text>')
    v.a(f'<rect x="{x0+100}" y="{y0+2}" width="200" height="20" rx="2" fill="#111"/><rect x="{x0+304}" y="{y0+2}" width="160" height="20" rx="2" fill="#111"/>')
    v.a(f'<rect x="{x0+100}" y="{y0+h-22}" width="160" height="20" rx="2" fill="#111"/><rect x="{x0+266}" y="{y0+h-22}" width="120" height="20" rx="2" fill="#111"/>')
    top = ['SCL', 'SDA', 'AREF', 'GND', '13', '12', '~11', '~10', '~9', '8', '7', '~6', '~5', '4', '~3', '2', 'TX 1', 'RX 0']
    T = {}; yt = y0 + 12
    for i, l in enumerate(top):
        x = x0 + 110 + 20 * i if i < 10 else x0 + 314 + 20 * (i - 10)
        T[l] = (x, yt)
        v.a(f'<rect x="{x-3.5}" y="{yt-3.5}" width="7" height="7" fill="#3a3d41"/><text class="w" transform="translate({x+3},{y0+30}) rotate(90)" style="font-size:9px">{l}</text>')
    bot = ['', 'IOREF', 'RESET', '3.3V', '5V', 'GND', 'GND', 'VIN']
    B = {}; yb = y0 + h - 12
    for i, l in enumerate(bot):
        x = x0 + 110 + 20 * i
        B.setdefault(l, (x, yb))
        v.a(f'<rect x="{x-3.5}" y="{yb-3.5}" width="7" height="7" fill="#3a3d41"/>' + (f'<text class="w" transform="translate({x+3},{y0+h-30}) rotate(-90)" style="font-size:9px">{l}</text>' if l else ''))
    for i in range(6):
        x = x0 + 276 + 20 * i
        v.a(f'<rect x="{x-3.5}" y="{yb-3.5}" width="7" height="7" fill="#3a3d41"/><text class="w" transform="translate({x+3},{y0+h-30}) rotate(-90)" style="font-size:9px">A{i}</text>')
    v.a(f'<text class="w" x="{x0+300}" y="{y0+88}" text-anchor="middle" style="font-size:9.5px">DIGITAL (PWM ~)</text>')
    return T, B

def ring(v, pt): v.a(f'<circle cx="{pt[0]}" cy="{pt[1]}" r="8.5" fill="none" stroke="{GLOW}" stroke-width="2.2"/>')

def power_supply(v, x, y, volt, top=False):
    v.a(f'<rect x="{x}" y="{y}" width="170" height="92" rx="6" fill="#d9dcdf" stroke="#9aa0a6"/><rect x="{x+12}" y="{y+12}" width="96" height="30" rx="3" fill="#1f2a1f"/>'
        f'<text x="{x+60}" y="{y+33}" text-anchor="middle" style="fill:#7cfc8a;font-family:var(--font-mono);font-size:14px">{volt}</text>'
        f'<circle cx="{x+142}" cy="{y+27}" r="9" fill="#8a8f96"/><text x="{x+85}" y="{y+64}" text-anchor="middle" style="font-size:11px">Power Supply</text>')
    if top: return (x + 60, y + 6), (x + 110, y + 6)
    return (x + 60, y + 86), (x + 110, y + 86)

def ps_terms(v, pp, pm):
    v.a(f'<circle cx="{pp[0]}" cy="{pp[1]}" r="7" fill="{C["red"]}"/><circle cx="{pm[0]}" cy="{pm[1]}" r="7" fill="{C["blk"]}"/>'
        f'<text x="{pp[0]-11}" y="{pp[1]+4}" text-anchor="end" style="font-size:11px;font-weight:700">＋</text><text x="{pm[0]+11}" y="{pm[1]+4}" style="font-size:11px;font-weight:700">−</text>')

def legend_box(v, x, y, w, title, rows):
    h = 30 + 15 * len(rows)
    v.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#ffffff" stroke="#cfd5db"/><text x="{x+12}" y="{y+20}" style="font-weight:700;font-size:12px">{title}</text>')
    for k, (col, t, new) in enumerate(rows):
        yy = y + 38 + 15 * k
        mark = '<tspan style="fill:#b55d1c;font-weight:700">② </tspan>' if new else ''
        v.a(f'<rect x="{x+12}" y="{yy-8}" width="9" height="9" fill="{col}"/><text x="{x+27}" y="{yy}" style="font-size:10.5px">{mark}{t}</text>')

# ---------------- 直流／TT：L293D 在麵包板上 ----------------
def motor_icon(v, x, y, kind, label):
    if kind == 'dc':
        v.a(f'<rect x="{x+8}" y="{y}" width="62" height="52" rx="8" fill="#9aa3ad" stroke="#6b7078"/><rect x="{x+70}" y="{y+18}" width="18" height="16" rx="2" fill="#c9ccd1"/><circle cx="{x+39}" cy="{y+26}" r="10" fill="#b9c0c7"/>')
    else:
        v.a(f'<rect x="{x+6}" y="{y+2}" width="62" height="48" rx="5" fill="#f1c232" stroke="#c99b12"/><rect x="{x+70}" y="{y-12}" width="20" height="76" rx="5" fill="#1b1b1d"/>')
    v.a(f'<rect x="{x}" y="{y+12}" width="8" height="8" fill="#c9a227"/><rect x="{x}" y="{y+32}" width="8" height="8" fill="#c9a227"/>')
    v.a(f'<text x="{x+40}" y="{y+70}" text-anchor="middle" style="font-size:11.5px;font-weight:700">{label}</text>')
    return (x, y + 16), (x, y + 36)

def l293d_fig(kind, step):
    v = SVG()
    # 麵包板
    v.a('<rect x="300" y="198" width="460" height="310" rx="5" fill="#f4f4f0" stroke="#c4c4bd"/>')
    v.a('<line x1="314" y1="205" x2="746" y2="205" stroke="#c5352d" stroke-width="1.6"/><line x1="314" y1="241" x2="746" y2="241" stroke="#235fb4" stroke-width="1.6"/>')
    v.a('<line x1="314" y1="463" x2="746" y2="463" stroke="#235fb4" stroke-width="1.6"/><line x1="314" y1="499" x2="746" y2="499" stroke="#c5352d" stroke-width="1.6"/>')
    v.a('<rect x="306" y="345" width="448" height="14" fill="#dedcd4"/>')
    cx = lambda c: 320 + 20 * (c - 1)
    rows_top, rows_bot = (258, 278, 298, 318, 338), (366, 386, 406, 426, 446)
    for c in range(1, 23):
        x = cx(c)
        for y in (214, 232, 472, 490) + rows_top + rows_bot:
            v.a(f'<rect x="{x-3}" y="{y-3}" width="6" height="6" rx="1" fill="#6a6e73"/>')
    v.a('<text x="308" y="218" style="fill:#c5352d;font-weight:700;font-size:11px" text-anchor="end">＋</text><text x="308" y="236" style="fill:#235fb4;font-weight:700;font-size:11px" text-anchor="end">−</text>')
    v.a('<text x="308" y="476" style="fill:#235fb4;font-weight:700;font-size:11px" text-anchor="end">−</text><text x="308" y="494" style="fill:#c5352d;font-weight:700;font-size:11px" text-anchor="end">＋</text>')
    # L293D：第 10–17 直排，缺口朝左
    v.a('<rect x="490" y="340" width="160" height="24" rx="3" fill="#2a2a2d"/><path d="M490 346a6 6 0 0 1 0 12" fill="#55595e"/><circle cx="500" cy="358" r="2.2" fill="#9aa0a6"/>')
    P = {}
    for n in range(1, 9):
        x = cx(10 + n - 1); P[n] = x
        v.a(f'<rect x="{x-2.5}" y="362" width="5" height="6" fill="#c0c4c8"/><text class="w" x="{x}" y="361" text-anchor="middle" style="font-size:7.5px">{n}</text>')
    for m in range(9, 17):
        x = cx(10 + 16 - m); P[m] = x
        v.a(f'<rect x="{x-2.5}" y="336" width="5" height="6" fill="#c0c4c8"/><text class="w" x="{x}" y="350" text-anchor="middle" style="font-size:7.5px">{m}</text>')
    v.lb(486, 356, 'L293D', '#17212b', 'end')
    # 其他零件
    T, B = uno(v, 40, 540)
    pp, pm = power_supply(v, 580, 580, '6.00 V', top=True)
    lab = '直流馬達' if kind == 'dc' else 'TT 馬達'
    m1a, m1b = motor_icon(v, 790, 384, kind, f'{lab} 1')
    if step == 2:
        m2a, m2b = motor_icon(v, 790, 236, kind, f'{lab} 2')
    # ---- 第 1 步的線 ----
    jb = 446  # 下排從 j 列接出
    v.wire(f'M{P[4]} {jb}V472', C['blk']); v.wire(f'M{P[5]} {jb}V472', C['blk'])
    v.wire(f'M{P[8]} {jb}V490', C['red'])
    v.wire(f'M{pp[0]} {pp[1]}C{pp[0]} 530 660 530 660 490', C['red'])
    v.wire(f'M{pm[0]} {pm[1]}C{pm[0]} 530 700 520 700 472', C['blk'])
    v.wire(f'M{T["GND"][0]} {T["GND"][1]}C{T["GND"][0]} 505 340 505 340 472', C['blk'])
    v.wire(f'M{P[1]} {jb}C{P[1]} 500 {T["~5"][0]} 500 {T["~5"][0]} {T["~5"][1]}', C['en1'], w=3.5)
    v.wire(f'M{P[2]} {jb}C{P[2]} 505 {T["7"][0]} 505 {T["7"][0]} {T["7"][1]}', C['in1'], w=3.5)
    v.wire(f'M{P[7]} {jb}C{P[7]} 512 {T["8"][0]} 505 {T["8"][0]} {T["8"][1]}', C['in2'], w=3.5)
    v.wire(f'M{P[16]} 258V170H12V772H{B["5V"][0]}V{B["5V"][1]}', C['org'])
    v.wire(f'M{P[3]} 386C680 386 740 {m1a[1]} {m1a[0]} {m1a[1]}', C['mot'], w=3.5)
    v.wire(f'M{P[6]} 426C700 426 740 {m1b[1]} {m1b[0]} {m1b[1]}', C['mot'], w=3.5)
    for k in ('GND', '~5', '7', '8'): ring(v, T[k])
    ring(v, B['5V'])
    # ---- 第 2 步的線 ----
    if step == 2:
        v.wire(f'M{P[13]} 258V232', C['blk'], True); v.wire(f'M{P[12]} 258V232', C['blk'], True)
        v.wire('M330 232V472', C['blk'], True)
        v.wire(f'M{P[9]} 258V178H282V528H{T["~6"][0]}V{T["~6"][1]}', C['en2'], True, 3.5)
        v.wire(f'M{P[10]} 258V184H276V522H{T["~9"][0]}V{T["~9"][1]}', C['in3'], True, 3.5)
        v.wire(f'M{P[15]} 258V190H270V516H{T["~10"][0]}V{T["~10"][1]}', C['in4'], True, 3.5)
        v.wire(f'M{P[14]} 298C680 298 740 {m2a[1]} {m2a[0]} {m2a[1]}', C['mot'], True, 3.5)
        v.wire(f'M{P[11]} 318C700 318 740 {m2b[1]} {m2b[0]} {m2b[1]}', C['mot'], True, 3.5)
        for k in ('~6', '~9', '~10'): ring(v, T[k])
    ps_terms(v, pp, pm)
    rows = [(C['red'], '電源 ＋ → 下 ＋ 軌 → 8 號腳（VCC2）', False),
            (C['org'], 'Arduino 5V → 16 號腳（VCC1）', False),
            (C['blk'], '電源 −、Arduino GND、4、5 號腳 → 下 − 軌', False),
            (C['en1'], '1 號腳 EN1 → D5（~5）', False),
            (C['in1'], '2 號腳 IN1 → D7', False),
            (C['in2'], '7 號腳 IN2 → D8', False),
            (C['mot'], f'3、6 號腳 → {lab} 1', False)]
    if step == 2:
        rows += [(C['en2'], '9 號腳 EN2 → D6（~6）', True),
                 (C['in3'], '10 號腳 IN3 → D9（~9）', True),
                 (C['in4'], '15 號腳 IN4 → D10（~10）', True),
                 (C['mot'], f'11、14 號腳 → {lab} 2', True),
                 (C['blk'], '12、13 號腳 → 上 − 軌；上下 − 軌相連', True)]
    v.a('<text x="300" y="160" style="font-weight:700">' + ('第 1 步：只用 L293D 左半邊' if step == 1 else '第 2 步：黃色光暈是新加的線') + '</text>')
    return v.out()

def servo_fig(step):
    v = SVG()
    pp, pm = power_supply(v, 30, 30, '5.00 V')
    # 麵包板（只畫上方電源軌與兩排孔）
    v.a('<rect x="250" y="168" width="620" height="100" rx="5" fill="#f4f4f0" stroke="#c4c4bd"/>')
    v.a('<line x1="262" y1="176" x2="858" y2="176" stroke="#c5352d" stroke-width="1.6"/><line x1="262" y1="216" x2="858" y2="216" stroke="#235fb4" stroke-width="1.6"/>')
    cx = lambda c: 280 + 20 * (c - 1)
    for c in range(1, 30):
        for y in (186, 206, 238, 256):
            v.a(f'<rect x="{cx(c)-3}" y="{y-3}" width="6" height="6" rx="1" fill="#6a6e73"/>')
    v.a('<text x="258" y="190" style="fill:#c5352d;font-weight:700;font-size:11px" text-anchor="end">＋</text><text x="258" y="210" style="fill:#235fb4;font-weight:700;font-size:11px" text-anchor="end">−</text>')
    def servo(x, label):
        v.a(f'<rect x="{x-20}" y="58" width="200" height="14" rx="7" fill="#2c66b8"/><rect x="{x}" y="34" width="160" height="70" rx="6" fill="#3b7dd8"/>'
            f'<circle cx="{x+40}" cy="60" r="15" fill="#f4f4f4" stroke="#b9bdc2"/><rect x="{x+34}" y="24" width="12" height="36" rx="4" fill="#f4f4f4" stroke="#b9bdc2"/>'
            f'<text class="wb" x="{x+104}" y="84" text-anchor="middle" style="font-size:12.5px">{label}</text>')
        for k, col in enumerate((C['brn'], C['red'], C['org'])):
            v.a(f'<path d="M{x+30+12*k} 104C{x+30+12*k} 120 {x+20+13*k} 118 {x+20+13*k} 130" fill="none" stroke="{col}" stroke-width="3"/>')
        v.a(f'<rect x="{x+12}" y="128" width="46" height="16" rx="2" fill="#1b1b1d"/>')
        return [(x + 20 + 13 * k, 144) for k in range(3)]
    T, B = uno(v, 40, 320)
    s1 = servo(320, '舵機 1')
    v.wire(f'M{pp[0]} {pp[1]-6}C{pp[0]} 170 300 150 300 186', C['red'])
    v.wire(f'M{pm[0]} {pm[1]-6}C{pm[0]} 180 320 170 320 206', C['blk'])
    v.wire(f'M{T["GND"][0]} {T["GND"][1]}C{T["GND"][0]} 280 280 290 280 206', C['blk'])
    v.wire(f'M{s1[0][0]} 144C{s1[0][0]} 170 360 180 360 206', C['brn'], w=3.5)
    v.wire(f'M{s1[1][0]} 144C{s1[1][0]} 160 380 170 380 186', C['red'], w=3.5)
    v.wire(f'M{s1[2][0]} 144C{s1[2][0]} 250 {T["~9"][0]} 260 {T["~9"][0]} {T["~9"][1]}', C['org'], w=3.5)
    for k in ('GND', '~9'): ring(v, T[k])
    if step == 2:
        s2 = servo(620, '舵機 2')
        v.wire(f'M{s2[0][0]} 144C{s2[0][0]} 170 660 180 660 206', C['brn'], True, 3.5)
        v.wire(f'M{s2[1][0]} 144C{s2[1][0]} 160 680 170 680 186', C['red'], True, 3.5)
        v.wire(f'M{s2[2][0]} 144C{s2[2][0]} 290 {T["~10"][0]} 280 {T["~10"][0]} {T["~10"][1]}', C['org'], True, 3.5)
        ring(v, T['~10'])
    ps_terms(v, pp, pm)
    rows = [(C['red'], '電源 ＋ → ＋ 軌 ← 舵機紅線', False),
            (C['blk'], '電源 −、Arduino GND → − 軌', False),
            (C['brn'], '舵機棕線 → − 軌', False),
            (C['org'], '舵機 1 橘線 → D9（~9）', False)]
    if step == 2:
        rows += [(C['red'], '舵機 2 紅線 → ＋ 軌', True), (C['brn'], '舵機 2 棕線 → − 軌', True), (C['org'], '舵機 2 橘線 → D10（~10）', True)]
    legend_box(v, 560, 300, 290, '第 1 步：一顆舵機' if step == 1 else '黃色光暈：第 2 步新加的線', rows)
    v.a('<text class="s" x="560" y="' + str(300 + 30 + 15 * len(rows) + 22) + '">Arduino 的 5V 不接舵機，舵機的電來自 Power Supply</text>')
    return v.out()

def fig(svg, vb, label, cap):
    return ('  <div class="fig real">' + NL + f'    <svg viewBox="{vb}" role="img" aria-label="{label}">' + svg + '</svg>' + NL +
            f'    <p class="cap"><b>怎麼看這張圖</b>：{cap}</p>' + NL + '  </div>' + NL)

DCCAP1 = '先找麵包板中間凹槽上的 L293D：缺口朝左，下排由左到右是 1 到 8 號腳，上排由右到左是 9 到 16 號腳，晶片上印著號碼。每支腳插在一個直排上，同一直排的 5 個孔是通的，所以線從同一直排的其他孔接出。右上方框列出每條線，Arduino 上的黃圈是要插的孔。'
DCCAP2 = '和第 1 步同一張電路，第 1 步的線全部不動。黃色光暈是新加的線：右半邊的 9、10、15 號腳接到 D6、D9、D10，11、14 號腳接第二顆馬達，12、13 號腳接上方的 − 軌。麵包板上下兩組電源軌內部<b>不相通</b>，所以左邊多一條黑線把上下的 − 軌接起來。'
SVCAP1 = '舵機的三條線先插進 Power Supply 供電的麵包板電源軌：紅線接 ＋ 軌、棕線接 − 軌；只有橘色訊號線接到 Arduino 的 ~9。Arduino 的 GND 也接到 − 軌，讓訊號有共同的零點。'
SVCAP2 = '第 1 步的線不動，第二顆舵機的紅、棕線一樣插電源軌，橘線接 ~10（黃色光暈）。兩顆舵機共用同一個 Power Supply，所以電源要撐得住兩顆一起動。'

def code(t): return '<pre class="code">' + t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') + '</pre>' + NL

A1 = '''// 示範 A-1：一顆直流馬達（L293D 左半邊）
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
}'''

A2 = '''// 示範 A-2：兩顆直流馬達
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
}'''

B2 = '''// 示範 B-2：兩顆 TT 馬達＝兩輪車（接線同示範 A 第 2 步）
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
}'''

C1 = '''// 示範 C-1：一顆舵機轉到指定角度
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
}'''

C2 = '''// 示範 C-2：兩顆舵機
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
}'''

D1 = '''// 示範 D-1：控制一顆舵機的轉動速度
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
}'''

D2 = '''// 示範 D-2：兩顆舵機用不同速度同時轉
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
}'''

def wtable(rows, new=False):
    h = '  <div class="tbl"><table>' + NL + '    <thead><tr><th>從</th><th>接到</th><th>說明</th></tr></thead>' + NL + '    <tbody>' + NL
    for a, b, c in rows:
        h += f'      <tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' + NL
    return h + '    </tbody></table></div>' + NL

def prose(*ps): return '  <div class="prose">' + NL + ''.join('    ' + x + NL for x in ps) + '  </div>' + NL

DC_VB = '0 140 900 640'; SV_VB = '0 0 900 545'
sec = ('<section id="steps">' + NL +
 '  <h2>一步一步：先接一顆，再加第二顆</h2>' + NL +
 '  <p class="intro"><b>這一節回答</b>：第一次在 Tinkercad 接馬達，要從哪裡開始？直流馬達、TT 馬達、舵機各自怎麼接、怎麼寫程式？先接一顆會動之後，加第二顆要多做什麼？</p>' + NL +
 '  <p class="key">每種馬達都分兩步：<b>第 1 步只接一顆</b>，確認接線和程式都對；<b>第 2 步再加第二顆</b>，只多接第二顆專用的線，第一顆的線完全不動。這樣出問題時，就知道一定出在新加的部分。</p>' + NL +
 '  <div class="tbl"><table>' + NL +
 '    <thead><tr><th>示範</th><th>零件</th><th>第 1 步：一顆</th><th>第 2 步：兩顆</th><th>Arduino 腳位</th></tr></thead>' + NL +
 '    <tbody>' + NL +
 '      <tr><th scope="row"><a href="#step-dc">A　直流馬達</a></th><td>DC Motor＋L293D</td><td>正轉加速、停、反轉</td><td>只轉一顆、同向、一正一反、一快一慢</td><td>D5、D7、D8 → 再加 D6、D9、D10</td></tr>' + NL +
 '      <tr><th scope="row"><a href="#step-tt">B　TT 馬達</a></th><td>Hobby Gearmotor＋L293D</td><td>把 A 的馬達換成 TT</td><td>兩輪車：前進、原地轉</td><td>同 A</td></tr>' + NL +
 '      <tr><th scope="row"><a href="#step-servo">C　舵機角度</a></th><td>Micro Servo</td><td>轉到 0°、90°、180°</td><td>兩顆鏡像擺動、各自定位</td><td>D9 → 再加 D10</td></tr>' + NL +
 '      <tr><th scope="row"><a href="#step-speed">D　舵機速度</a></th><td>Micro Servo</td><td>一快一慢地轉</td><td>兩顆用不同速度同時轉</td><td>同 C</td></tr>' + NL +
 '    </tbody></table></div>' + NL +
 prose('<p>A、B 用同一個電路（直流馬達和 TT 馬達只差在零件），C、D 用同一個電路。建議每組各建一個新的 Circuit。腳位和後面的<a href="#dc">兩輪車練習</a>、<a href="#servo">舵機練習</a>相同，做完這一節可以直接接著做。</p>') +

 '  <h3 id="step-dc">示範 A：直流馬達（DC Motor）</h3>' + NL +
 prose('<p><b>要用的零件</b>：Arduino Uno R3、Breadboard（麵包板）、L293D、DC Motor 兩顆（第 2 步才用第二顆）、Power Supply（設 6 V）。L293D 的腳位對照見<a href="#dc">下一節</a>，這裡先照圖接。</p>',
       '<p><b>第 1 步：一顆直流馬達。</b>只用 L293D 的左半邊（1 到 8 號腳）。</p>') +
 fig(l293d_fig('dc', 1), DC_VB, '示範 A 第 1 步擬真接線圖：L293D 插在麵包板中間凹槽，缺口朝左。16 號腳 VCC1 接 Arduino 5V；8 號腳 VCC2 接下方＋軌，＋軌接 Power Supply 正極；4、5 號腳與 Power Supply 負極、Arduino GND 接下方−軌；1 號腳 EN1 接 D5、2 號腳 IN1 接 D7、7 號腳 IN2 接 D8；3、6 號腳接直流馬達 1', DCCAP1) +
 wtable([('L293D', '麵包板中間凹槽', '缺口朝左，下排是 1–8 號腳'),
         ('Power Supply ＋', '下方 ＋ 軌', '先設成 6 V'),
         ('Power Supply −、Arduino GND', '下方 − 軌', '共地'),
         ('L293D 8（VCC2）', '下方 ＋ 軌', '馬達用的電'),
         ('L293D 4、5（GND）', '下方 − 軌', ''),
         ('L293D 16（VCC1）', 'Arduino 5V', '晶片自己用的電，和 VCC2 不要接在一起'),
         ('L293D 1（EN1）、2（IN1）、7（IN2）', 'D5、D7、D8', 'EN 決定速度，IN1、IN2 決定方向'),
         ('L293D 3、6（OUT1、OUT2）', '直流馬達 1 的兩端', '')]) +
 prose('<p><b>這支程式在做什麼</b>：<code>setMotor()</code> 用一個數字控制馬達：正數正轉、負數反轉、0 停止，大小就是速度。主程式讓馬達從 0 慢慢加速到全速，停一下，再半速反轉。</p>',
       '<p><b>應該看到</b>：馬達轉起來越來越快，停下，再往反方向轉，序列埠印出目前的動作。</p>') + code(A1) +
 prose('<p><b>第 2 步：加第二顆直流馬達。</b>第 1 步的線全部保留，只加右半邊（9 到 16 號腳）的線。</p>') +
 fig(l293d_fig('dc', 2), DC_VB, '示範 A 第 2 步擬真接線圖：在第 1 步的電路上，新加 9 號腳 EN2 接 D6、10 號腳 IN3 接 D9、15 號腳 IN4 接 D10，11、14 號腳接直流馬達 2，12、13 號腳接上方−軌，並用一條線把上下兩條−軌接起來', DCCAP2) +
 wtable([('L293D 9（EN2）、10（IN3）、15（IN4）', 'D6、D9、D10', '第二顆的速度與方向'),
         ('L293D 11、14（OUT3、OUT4）', '直流馬達 2 的兩端', ''),
         ('L293D 12、13（GND）', '上方 − 軌', ''),
         ('上方 − 軌', '下方 − 軌', '上下兩組電源軌內部不相通，一定要接')]) +
 prose('<p><b>這支程式在做什麼</b>：把 A-1 的 <code>setMotor()</code> 改成多收三個參數（EN、IN 兩支腳），同一個函式就能控制任何一顆。<code>both()</code> 同時設定兩顆，並印出數值。</p>',
       '<p><b>應該看到</b>：先只有第一顆轉，再只有第二顆轉，接著兩顆同向、一正一反、一快一慢，最後停下。</p>') + code(A2) +

 '  <h3 id="step-tt">示範 B：TT 馬達（Hobby Gearmotor）</h3>' + NL +
 prose('<p>Tinkercad 的 Hobby Gearmotor 就是 TT 減速馬達：裡面是一顆同樣的直流馬達，加上一組減速齒輪，所以輸出軸轉得比較慢、力氣比較大。在電路上它和 DC Motor 完全一樣，接法、程式都直接沿用示範 A。</p>',
       '<p><b>第 1 步：一顆 TT 馬達。</b>把示範 A 第 1 步的 DC Motor 刪掉，換成一顆 Hobby Gearmotor，兩支腳一樣接 L293D 的 3、6 號腳，執行 A-1 程式。比較看看兩種馬達在模擬畫面上的轉動有什麼不同。</p>',
       '<p><b>第 2 步：加第二顆，變成兩輪車。</b>照示範 A 第 2 步的接法，第二顆 Hobby Gearmotor 接 11、14 號腳。兩顆 TT 馬達一左一右，就是 TT 兩輪車的驅動部分。</p>') +
 fig(l293d_fig('tt', 2), DC_VB, '示範 B 第 2 步擬真接線圖：接法和示範 A 第 2 步相同，兩顆直流馬達換成兩顆 Hobby Gearmotor（TT 馬達）', '接線和示範 A 第 2 步完全相同，只是兩顆馬達換成 TT 馬達。TT 馬達 1 當左輪、TT 馬達 2 當右輪。') +
 prose('<p><b>這支程式在做什麼</b>：函式和 A-2 相同，只是用「左輪、右輪」來想：兩輪同向是前進，一正一反是原地轉。</p>',
       '<p><b>應該看到</b>：兩顆同向轉 → 停 → 一正一反 → 反過來 → 停。加上向左畫弧、後退的完整版本，就是下一節的<a href="#dc">練習 1</a>。</p>') + code(B2) +

 '  <h3 id="step-servo">示範 C：舵機角度（Micro Servo）</h3>' + NL +
 prose('<p><b>要用的零件</b>：Arduino Uno R3、Breadboard、Micro Servo 兩顆（第 2 步才用第二顆）、Power Supply（設 5 V）。</p>',
       '<p><b>第 1 步：一顆舵機。</b>舵機的電由 Power Supply 經過麵包板電源軌供應，Arduino 只送訊號。</p>') +
 fig(servo_fig(1), SV_VB, '示範 C 第 1 步擬真接線圖：Power Supply 設 5 V，正負極接麵包板＋軌與−軌；舵機 1 紅線接＋軌、棕線接−軌、橘線接 Arduino ~9；Arduino GND 接−軌', SVCAP1) +
 wtable([('Power Supply ＋、−', '麵包板 ＋ 軌、− 軌', '先設成 5 V'),
         ('Arduino GND', '− 軌', '共地'),
         ('舵機 1 紅線、棕線', '＋ 軌、− 軌', '不接 Arduino 的 5V'),
         ('舵機 1 橘線', 'D9（~9）', '程式寫 <code>attach(9)</code>')]) +
 prose('<p><b>這支程式在做什麼</b>：<code>write(角度)</code> 只是告訴舵機「去這個角度」，舵機內部會自己用最快的速度轉過去並停住。程式依序給 0°、90°、180°、90°，每個角度停 1 秒。</p>',
       '<p><b>應該看到</b>：擺臂在三個位置之間跳動，序列埠印出角度。</p>') + code(C1) +
 prose('<p><b>第 2 步：加第二顆舵機。</b>第二顆的紅、棕線一樣插電源軌，橘線接 D10（~10）。</p>') +
 fig(servo_fig(2), SV_VB, '示範 C 第 2 步擬真接線圖：在第 1 步的電路上，新加舵機 2：紅線接＋軌、棕線接−軌、橘線接 Arduino ~10', SVCAP2) +
 wtable([('舵機 2 紅線、棕線', '＋ 軌、− 軌', '和舵機 1 共用電源'),
         ('舵機 2 橘線', 'D10（~10）', '程式寫 <code>attach(10)</code>')]) +
 prose('<p><b>這支程式在做什麼</b>：每顆舵機各有一個 <code>Servo</code> 物件。先讓兩顆鏡像擺動（一顆 a 度、另一顆 180 − a 度），再讓兩顆各自轉到不同角度。</p>',
       '<p><b>應該看到</b>：兩支擺臂像兩扇門一樣同時打開、關上，接著停在 30° 和 120°。</p>',
       '<p>注意：<code>Servo</code> 程式庫在 Uno 上會佔用一個計時器，用了它之後，D9、D10 就不能再用 <code>analogWrite()</code> 調速。所以舵機接 D9、D10，直流馬達的 EN 用 D5、D6。</p>') + code(C2) +

 '  <h3 id="step-speed">示範 D：舵機速度</h3>' + NL +
 '  <p class="key">舵機沒有「速度」這個命令：<code>write()</code> 一給新角度，它就用最快的速度衝過去。要讓它慢慢轉，就把一次大的轉動拆成很多個 1° 的小步，每步之間等一下：<b>每步等得越久，轉得越慢</b>。</p>' + NL +
 prose('<p><b>第 1 步：一顆舵機變速。</b>接線同示範 C 第 1 步。</p>',
       '<p><b>這支程式在做什麼</b>：<code>moveSlow(目標, 每度毫秒)</code> 每次只轉 1°，再等指定的毫秒數。算一次：每度 5 ms，轉 180° 約 180 × 5 = 900 ms；每度 20 ms 約 3.6 秒。</p>',
       '<p><b>應該看到</b>：擺臂快速轉到 180°，再慢慢轉回 0°。如果「快」那一段看起來沒有更快，是因為已經到了舵機本身的最高速度，等待時間再短也不會更快。</p>') + code(D1) +
 prose('<p><b>第 2 步：兩顆舵機用不同速度同時轉。</b>接線同示範 C 第 2 步。</p>',
       '<p>如果直接呼叫兩次 <code>moveSlow()</code>，兩顆只會輪流轉，因為 <code>delay()</code> 等待的時候整個程式都停住。改用 <code>millis()</code>（開機到現在的毫秒數）：每次 <code>loop()</code> 都檢查每一顆「離上一步過了多久」，時間到的那一顆才走 1°，然後馬上去檢查下一顆，程式從不停下來等。</p>',
       '<p><b>應該看到</b>：兩顆從 0° 同時出發。舵機 1 每度 10 ms，約 1.8 秒走完 180°；舵機 2 每度 30 ms，約 5.4 秒。舵機 1 來回擺了大約三趟，舵機 2 才走完一趟，序列埠印出每次掉頭。實體舵機的版本見 <a href="mg996r-servo-b01.html#code">MG996R 講義的程式 4</a>。</p>') + code(D2) +
 '  <div class="recap"><p><b>重點回顧</b></p><ul>' + NL +
 '    <li>先接一顆、確認會動，再加第二顆；第二顆只加新的線，第一顆的線不動。</li>' + NL +
 '    <li>直流馬達和 TT 馬達的接法、程式相同；L293D 左半邊控制第一顆，右半邊控制第二顆。麵包板上下兩組電源軌要用線接起來。</li>' + NL +
 '    <li>舵機的電來自 Power Supply，Arduino 只送訊號；第二顆舵機只多一條訊號線。</li>' + NL +
 '    <li>舵機速度靠「每次 1°、每步等一下」；兩顆不同速度要用 <code>millis()</code>，不能用 <code>delay()</code>。</li>' + NL +
 '  </ul></div>' + NL +
 '</section>' + NL + NL)

anchor = '<section id="dc">'
assert s.count(anchor) == 1 and 'id="steps"' not in s
s = s.replace(anchor, sec + anchor)
def rep(o, n):
    global s
    assert s.count(o) == 1, o
    s = s.replace(o, n)
rep('<a href="#start">開始使用</a>', '<a href="#start">開始使用</a><a href="#steps">一步一步</a>')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
