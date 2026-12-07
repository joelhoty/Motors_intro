# 把 tt-motor-b01.html 的「線路圖」換成擬真的接線放大圖。用法：python -I gen_ttwire.py tt-motor-b01.html
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
NL = '\r\n'
g = []; A = g.append

# ---------- L298N 模組 ----------
A('<text x="460" y="38" text-anchor="middle" style="font-weight:700">L298N 模組（散熱片朝上）</text>')
A('<rect x="300" y="50" width="320" height="252" rx="6" fill="#c0392b"/>')
for x, y in ((312, 62), (608, 62), (312, 290), (608, 290)):
    A(f'<circle cx="{x}" cy="{y}" r="5" fill="#eef0f2"/>')
A('<rect x="400" y="58" width="120" height="84" rx="3" fill="#1b1b1d"/>')
for i in range(9):
    A(f'<rect x="{406 + 12 * i}" y="62" width="6" height="76" fill="#3a3a3e"/>')
A('<rect x="420" y="150" width="80" height="22" rx="2" fill="#1b1b1d"/><text class="w" x="460" y="165" text-anchor="middle">L298N</text>')
# 馬達端子
A('<rect x="284" y="148" width="34" height="94" rx="3" fill="#2a6cc4"/><rect x="602" y="148" width="34" height="94" rx="3" fill="#2a6cc4"/>')
for x in (301, 619):
    for y in (172, 218):
        A(f'<circle cx="{x}" cy="{y}" r="10" fill="#d9dce0" stroke="#8a8f96"/><path d="M{x-6} {y}H{x+6}" stroke="#8a8f96" stroke-width="2"/>')
A('<text class="w" x="324" y="176">OUT1</text><text class="w" x="324" y="222">OUT2</text><text class="w" x="596" y="176" text-anchor="end">OUT3</text><text class="w" x="596" y="222" text-anchor="end">OUT4</text>')
# 電源端子
A('<rect x="330" y="268" width="114" height="36" rx="3" fill="#2a6cc4"/>')
for x, l in ((350, '12V'), (387, 'GND'), (424, '5V')):
    A(f'<circle cx="{x}" cy="286" r="10" fill="#d9dce0" stroke="#8a8f96"/><path d="M{x} 280V292" stroke="#8a8f96" stroke-width="2"/><text class="w" x="{x}" y="262" text-anchor="middle">{l}</text>')
A('<rect x="384" y="206" width="16" height="30" rx="2" fill="#1b1b1d"/><text class="w" x="406" y="218">5V-EN</text><text class="w" x="406" y="230">保留</text>')
# 控制排針：ENA IN1 IN2 IN3 IN4 ENB
pins = [('ENA', 476), ('IN1', 500), ('IN2', 524), ('IN3', 548), ('IN4', 572), ('ENB', 596)]
A('<rect x="464" y="276" width="144" height="20" rx="2" fill="#1b1b1d"/>')
for l, x in pins:
    A(f'<rect x="{x-3.5}" y="282.5" width="7" height="7" fill="#d6b21f"/><text class="w" x="{x}" y="250" text-anchor="middle" style="font-size:8.5px">{l}</text>')
for x in (476, 596):
    A(f'<rect x="{x-7}" y="256" width="14" height="14" fill="#1b1b1d"/><rect x="{x-3.5}" y="259.5" width="7" height="7" fill="#d6b21f"/>'
      f'<rect x="{x-10}" y="253" width="20" height="45" rx="3" fill="none" stroke="#ffd34d" stroke-width="1.5" stroke-dasharray="4 3"/>')
A('<text class="w" x="520" y="198" text-anchor="middle" style="font-size:10px">ENA、ENB 的跳線帽拔掉</text><text class="w" x="520" y="212" text-anchor="middle" style="font-size:10px">杜邦線插下面那根</text>')

# ---------- TT 馬達 ----------
def tt(side):
    if side == 'L':
        A('<rect x="40" y="110" width="30" height="140" rx="6" fill="#1b1b1d"/><rect x="72" y="140" width="118" height="70" rx="5" fill="#f1c232" stroke="#c99b12"/><rect x="190" y="150" width="50" height="50" rx="6" fill="#e6e8ea" stroke="#9aa0a6"/>')
        A('<rect x="240" y="156" width="8" height="8" fill="#c9a227"/><rect x="240" y="184" width="8" height="8" fill="#c9a227"/><ellipse cx="252" cy="176" rx="4" ry="7" fill="#e08a2c"/>')
        A('<path class="jw" d="M248 160C272 160 276 172 301 172" stroke="#c5352d" style="stroke-width:3.5"/><path class="jw" d="M248 188C272 188 276 218 301 218" stroke="#1b1b1d" style="stroke-width:3.5"/>')
    else:
        A('<rect x="830" y="110" width="30" height="140" rx="6" fill="#1b1b1d"/><rect x="710" y="140" width="118" height="70" rx="5" fill="#f1c232" stroke="#c99b12"/><rect x="660" y="150" width="50" height="50" rx="6" fill="#e6e8ea" stroke="#9aa0a6"/>')
        A('<rect x="652" y="156" width="8" height="8" fill="#c9a227"/><rect x="652" y="184" width="8" height="8" fill="#c9a227"/><ellipse cx="648" cy="176" rx="4" ry="7" fill="#e08a2c"/>')
        A('<path class="jw" d="M652 160C628 160 624 172 619 172" stroke="#c5352d" style="stroke-width:3.5"/><path class="jw" d="M652 188C628 188 624 218 619 218" stroke="#1b1b1d" style="stroke-width:3.5"/>')
tt('L'); tt('R')
A('<text x="140" y="96" text-anchor="middle">左馬達 → OUT1、OUT2</text><text class="s" x="140" y="270" text-anchor="middle">兩端子間焊 0.1 µF（橘色）</text>')
A('<text x="760" y="96" text-anchor="middle">右馬達 → OUT3、OUT4</text><text class="s" x="760" y="270" text-anchor="middle">兩端子間焊 0.1 µF（橘色）</text>')

# ---------- 電池盒 ----------
A('<rect x="30" y="304" width="210" height="112" rx="8" fill="#222428"/>')
A('<rect x="44" y="318" width="150" height="38" rx="9" fill="#2a8f9e"/><rect x="194" y="330" width="8" height="14" rx="2" fill="#c9ccd1"/><text class="w" x="119" y="341" text-anchor="middle">18650 3.7 V</text>')
A('<rect x="52" y="364" width="150" height="38" rx="9" fill="#2a8f9e"/><rect x="44" y="376" width="8" height="14" rx="2" fill="#c9ccd1"/><text class="w" x="127" y="387" text-anchor="middle">18650 3.7 V</text>')
A('<rect x="212" y="346" width="16" height="24" rx="2" fill="#555"/><rect x="215" y="350" width="10" height="9" fill="#c5352d"/>')
A('<text x="135" y="436" text-anchor="middle">電池盒：2 節 18650 串聯，7.4 V</text><text class="s" x="135" y="453" text-anchor="middle">附開關，接線時先關掉</text>')
A('<path class="jw" d="M240 326C300 326 350 320 350 296" stroke="#c5352d"/>')
A('<path class="jw" d="M240 394C330 394 387 370 387 296" stroke="#1b1b1d"/>')

# ---------- Arduino Uno ----------
A('<rect x="240" y="480" width="520" height="232" rx="10" fill="#1d7a9c"/>')
A('<rect x="224" y="520" width="60" height="50" rx="3" fill="#c9ccd1" stroke="#8a8f96"/><rect x="230" y="628" width="52" height="44" rx="3" fill="#1b1b1d"/>')
A('<rect x="520" y="596" width="180" height="30" rx="3" fill="#1b1b1d"/><text class="w" x="610" y="615" text-anchor="middle">ATmega328P</text>')
A('<text class="wb" x="304" y="606">UNO</text><text class="w" x="304" y="622">ARDUINO</text><text class="w" x="560" y="566" text-anchor="middle" style="font-size:10px">DIGITAL (PWM ~)</text>')
A('<rect x="350" y="486" width="218" height="20" rx="2" fill="#111"/><rect x="570" y="486" width="174" height="20" rx="2" fill="#111"/>')
A('<rect x="350" y="684" width="174" height="20" rx="2" fill="#111"/><rect x="538" y="684" width="130" height="20" rx="2" fill="#111"/>')
top = ['SCL', 'SDA', 'AREF', 'GND', '13', '12', '~11', '~10', '~9', '8', '7', '~6', '~5', '4', '~3', '2', 'TX 1', 'RX 0']
TX = {}
for i, l in enumerate(top):
    x = 360 + 22 * i if i < 10 else 580 + 22 * (i - 10)
    TX[l] = x
    A(f'<rect x="{x-4}" y="492" width="8" height="8" fill="#3a3d41"/><text class="w" transform="translate({x+3},514) rotate(90)" style="font-size:9.5px;font-weight:700">{l}</text>')
bot = ['', 'IOREF', 'RESET', '3.3V', '5V', 'GND', 'GND', 'VIN']
BX = {}
for i, l in enumerate(bot):
    x = 360 + 22 * i
    BX.setdefault(l, x)
    A(f'<rect x="{x-4}" y="690" width="8" height="8" fill="#3a3d41"/>' + (f'<text class="w" transform="translate({x+3},676) rotate(-90)" style="font-size:9.5px;font-weight:700">{l}</text>' if l else ''))
for i in range(6):
    x = 548 + 22 * i
    A(f'<rect x="{x-4}" y="690" width="8" height="8" fill="#3a3d41"/><text class="w" transform="translate({x+3},676) rotate(-90)" style="font-size:9.5px;font-weight:700">A{i}</text>')
for l in ('GND', '~10', '~9', '8', '7', '~6', '~5'):
    A(f'<circle cx="{TX[l]}" cy="496" r="9.5" fill="none" stroke="#ffd34d" stroke-width="2.2"/>')
A(f'<circle cx="{BX["5V"]}" cy="694" r="9.5" fill="none" stroke="#ffd34d" stroke-width="2.2"/>')

# ---------- 杜邦線：共地、5V、六條控制線 ----------
A(f'<path class="jw" d="M387 296C387 400 {TX["GND"]} 400 {TX["GND"]} 490" stroke="#1b1b1d"/>')
A(f'<path class="jw" d="M424 296C424 380 205 400 205 560C205 738 {BX["5V"]} 738 {BX["5V"]} 700" stroke="#e08a2c"/>')
ctl = [('ENA', '~5', '#d6b21f'), ('IN1', '7', '#2f9e5b'), ('IN2', '8', '#2f6fb5'), ('IN3', '~9', '#7b4fb5'), ('IN4', '~10', '#8a8f96'), ('ENB', '~6', '#e86aa6')]
px = dict(pins)
for k, (a, b, col) in enumerate(ctl):
    x1, x2 = px[a], TX[b]; cy = 372 + 10 * k
    A(f'<path class="jw" d="M{x1} 296C{x1} {cy} {x2} {cy + 20} {x2} 490" stroke="{col}" style="stroke-width:3.5"/>')

# ---------- 對照程式 ----------
A('<rect x="664" y="296" width="226" height="172" rx="6" fill="#ffffff" stroke="#cfd5db"/>')
A('<text x="678" y="318" style="font-weight:700">對照程式</text><text class="s" x="678" y="336">L298N → Arduino 板上印的字</text><text class="s" x="882" y="336" text-anchor="end">程式寫</text>')
rows = [('ENA', 'D5（~5）', 'ENA = 5'), ('IN1', 'D7', 'IN1 = 7'), ('IN2', 'D8', 'IN2 = 8'), ('IN3', 'D9（~9）', 'IN3 = 9'), ('IN4', 'D10（~10）', 'IN4 = 10'), ('ENB', 'D6（~6）', 'ENB = 6')]
for k, ((a, b, c), (_, _, col)) in enumerate(zip(rows, ctl)):
    y = 356 + 18 * k
    A(f'<rect x="678" y="{y-9}" width="10" height="10" fill="{col}"/><text x="694" y="{y}" style="font-size:11.5px">{a} → {b}</text><text x="882" y="{y}" text-anchor="end" style="font-family:var(--font-mono);font-size:11px;fill:#b55d1c;font-weight:600">{c}</text>')
A('<text class="s" x="678" y="462">程式 5：左、右碼盤接 D2、D3</text>')

# ---------- 步驟編號與標籤 ----------
def bd(x, y, n): A(f'<circle class="bd" cx="{x}" cy="{y}" r="11"/><text class="bn" x="{x}" y="{y+4}" text-anchor="middle">{n}</text>')
bd(298, 324, 1); bd(270, 386, 1); bd(398, 432, 2); bd(205, 600, 3); bd(468, 440, 4); bd(270, 142, 5); bd(630, 142, 5)
A('<text class="lb" x="380" y="458" text-anchor="end">共地</text><text class="lb" x="196" y="646" text-anchor="end">5V 端子 → Uno 5V</text>')

svg = ''.join(g)
fig = ('  <div class="fig real">' + NL +
       '    <svg viewBox="0 0 900 750" role="img" aria-label="接線放大圖：L298N 模組、18650 電池盒、左右兩顆 TT 馬達與 Arduino Uno 的實際接線。電池紅線接 12V 端子、黑線接 GND 端子；GND 端子接 Arduino 上排的 GND；5V 端子接 Arduino 下排 POWER 區的 5V；ENA、IN1、IN2、IN3、IN4、ENB 六支排針依序接 Arduino 上排的 ~5、7、8、~9、~10、~6；左馬達接 OUT1、OUT2，右馬達接 OUT3、OUT4">' + svg + '</svg>' + NL +
       '    <p class="cap"><b>怎麼看這張圖</b>：先看 L298N 下緣：左邊藍色端子是電源（12V、GND、5V），右邊黑色排針是六條控制線。每條杜邦線順著顏色往下，就落在 Arduino 上排印著那個號碼的孔，黃圈是要插的孔；右邊方框把每條線翻成程式第一行的寫法。Arduino 板上的號碼由右往左是 0、1、2…，和 L298N 排針的順序不同，所以六條控制線會交叉，這是正常的。黃色虛線框是 ENA、ENB 拔掉跳線帽的位置，杜邦線插下面那根。5V 那條線接的是 Arduino 下排 POWER 區的 5V，所以從板子外圍繞過去。圓形數字是接線順序。</p>' + NL +
       '  </div>' + NL)

k = s.index('aria-label="接線圖：電池、L298N、Arduino Uno 與左右兩顆 TT 馬達')
a = s.rindex('  <div class="fig">', 0, k)
endmark = '</p>' + NL + '  </div>' + NL
e = s.index(endmark, s.index('<p class="cap">', k)) + len(endmark)
s = s[:a] + fig + s[e:]

def rep(o, n):
    global s
    assert s.count(o) == 1, o
    s = s.replace(o, n)
rep('    <h3>線路圖</h3></div>', '    <h3>接線放大圖</h3><p>下圖把 L298N 的端子與排針、Arduino 上下兩排的每一個孔都照實際順序畫出來，每條線插在哪個孔都看得到。</p></div>')
rep('<p>上面的線路圖只表示「誰接到誰」。實際的零件外觀與接線位置大致如下。', '<p>上面的放大圖看的是每條線插在哪個孔；這張看的是零件裝在車上的位置。')
rep('Arduino 上的數字是板子上真正印的腳位號碼，順序和線路圖不同，所以六條控制線會交叉，這是正常的。', '六條控制線一樣會交叉，原因見上一張圖的說明。')
if '.fig.real text.lb' not in s:
    rep('.fig.real text.bn{', '.fig.real text.lb{font-size:11.5px;font-weight:700;stroke:#eef0f2;stroke-width:4;paint-order:stroke;stroke-linejoin:round}' + NL + '.fig.real text.bn{')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
