# 把 mg996r-servo-b01.html 的「線路圖」換成擬真的接線放大圖。用法：python -I gen_mgwire.py mg996r-servo-b01.html
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
NL = '\r\n'
g = []; A = g.append
RED, BLK, BRN, ORG, GLOW = '#c5352d', '#1b1b1d', '#6b4423', '#e08a2c', '#ffd34d'

def wire(d, col, w=4.5): A(f'<path class="jw" d="{d}" stroke="{col}" style="stroke-width:{w};stroke-linejoin:round"/>')
def num(x, y, n): A(f'<g class="num"><circle cx="{x}" cy="{y}" r="10"/><text x="{x}" y="{y+4}">{n}</text></g>')
def lb(x, y, t, col='#17212b', anchor='start'): A(f'<text class="lb" x="{x}" y="{y}" text-anchor="{anchor}" style="fill:{col}">{t}</text>')

# ---------- 電池盒（4 顆 3 號鎳氫）----------
A('<rect x="30" y="40" width="220" height="108" rx="8" fill="#222428"/>')
for k in range(4):
    x = 40 + 51 * k
    tip = 'y="34"' if k % 2 == 0 else 'y="140"'
    A(f'<rect x="{x}" y="52" width="44" height="84" rx="8" fill="#3e8f5a"/><rect x="{x+15}" {tip} width="14" height="8" rx="2" fill="#c9ccd1"/><text class="w" x="{x+22}" y="98" text-anchor="middle">1.2V</text>')
A('<text x="140" y="170" text-anchor="middle">外接電源：4 顆 3 號鎳氫電池（4.8 V）</text><text class="s" x="140" y="186" text-anchor="middle">也可換成 5–6 V、3 A 以上的變壓器</text>')

# ---------- 麵包板 ----------
A('<rect x="300" y="214" width="560" height="150" rx="5" fill="#fbfbf8" stroke="#c4c4bd"/>')
A('<line x1="314" y1="222" x2="846" y2="222" stroke="#c5352d" stroke-width="1.8"/><line x1="314" y1="260" x2="846" y2="260" stroke="#235fb4" stroke-width="1.8"/>')
cx = lambda c: 320 + 20 * (c - 1)
for c in range(1, 27):
    for y in (232, 250, 282, 300, 318, 336, 354):
        A(f'<rect x="{cx(c)-3}" y="{y-3}" width="6" height="6" rx="1" fill="#6a6e73"/>')
A('<text x="308" y="236" text-anchor="end" style="fill:#c5352d;font-weight:700">＋</text><text x="308" y="254" text-anchor="end" style="fill:#235fb4;font-weight:700">−</text>')
A('<text class="s" x="858" y="382" text-anchor="end">麵包板電源軌：同一橫排的孔都是通的</text>')

# ---------- 電解電容（立在電源軌上）----------
c8, c9 = cx(8), cx(9)
A(f'<line x1="{c8}" y1="176" x2="{c8}" y2="232" stroke="#9aa0a6" stroke-width="3"/><line x1="{c9}" y1="176" x2="{c9}" y2="250" stroke="#9aa0a6" stroke-width="3"/>')
A(f'<rect x="{c8-14}" y="108" width="48" height="70" rx="7" fill="#23324a"/><rect x="{c9}" y="108" width="14" height="70" rx="4" fill="#c8ccd2"/>')
A(f'<text x="{c9+7}" y="134" text-anchor="middle" style="fill:#23324a;font-weight:700;font-size:11px">−</text><text x="{c9+7}" y="158" text-anchor="middle" style="fill:#23324a;font-weight:700;font-size:11px">−</text>')
A(f'<text x="{c9-10}" y="58" text-anchor="middle">電解電容 470–1000 µF</text><text class="s" x="{c9-10}" y="75" text-anchor="middle">長腳插 ＋ 軌，</text><text class="s" x="{c9-10}" y="91" text-anchor="middle">白條紋（−）那側插 − 軌</text>')

# ---------- MG996R ----------
A('<g transform="translate(620,40)">'
  '<rect x="-10" y="-26" width="124" height="13" rx="6.5" fill="#f4f4f4" stroke="#b9bdc2"/><circle cx="52" cy="-19.5" r="6" fill="#d9dce0" stroke="#9aa0a6"/>'
  '<rect x="40" y="-13" width="24" height="13" fill="#c9a227"/>'
  '<rect x="-24" y="32" width="228" height="13" rx="3" fill="#2a2a2d"/><circle cx="-12" cy="38.5" r="3.5" fill="#eef0f2"/><circle cx="192" cy="38.5" r="3.5" fill="#eef0f2"/>'
  '<rect width="180" height="118" rx="6" fill="#18181a"/><line x1="0" y1="26" x2="180" y2="26" stroke="#333" stroke-width="1.5"/>'
  '<rect x="22" y="52" width="136" height="48" rx="4" fill="#2e2e33"/><text class="wb" x="90" y="76" text-anchor="middle">MG996R</text><text class="w" x="90" y="92" text-anchor="middle">METAL GEAR · 180°</text></g>')
A('<text class="s" x="710" y="8" text-anchor="middle">擺臂先不要裝，校正後再裝</text>')
# 原廠線 → 母座接頭（由左到右：棕、紅、橘）
for k, col in enumerate((BRN, RED, ORG)):
    A(f'<path class="lead" d="M{640+10*k} 158C{640+10*k} 172 {606+14*k} 168 {606+14*k} 180" stroke="{col}"/>')
A('<rect x="594" y="178" width="50" height="18" rx="2" fill="#1b1b1d"/>')
A('<text class="s" x="652" y="191">舵機接頭（母座）：棕、紅、橘</text>')
pB, pR, pO = (606, 196), (620, 196), (634, 196)

# ---------- Arduino Uno（數位排針在上）----------
x0, y0 = 40, 400
A(f'<rect x="{x0}" y="{y0}" width="480" height="210" rx="10" fill="#1d7a9c"/>')
A(f'<rect x="{x0-16}" y="{y0+34}" width="56" height="46" rx="3" fill="#c9ccd1" stroke="#8a8f96"/><rect x="{x0-10}" y="{y0+140}" width="48" height="40" rx="3" fill="#1b1b1d"/>')
A(f'<rect x="{x0+250}" y="{y0+112}" width="170" height="28" rx="3" fill="#1b1b1d"/><text class="w" x="{x0+335}" y="{y0+130}" text-anchor="middle">ATmega328P</text>')
A(f'<text class="wb" x="{x0+62}" y="{y0+120}">UNO</text><text class="w" x="{x0+62}" y="{y0+136}">ARDUINO</text>')
A(f'<rect x="{x0+100}" y="{y0+2}" width="200" height="20" rx="2" fill="#111"/><rect x="{x0+304}" y="{y0+2}" width="160" height="20" rx="2" fill="#111"/>')
A(f'<rect x="{x0+100}" y="{y0+188}" width="160" height="20" rx="2" fill="#111"/><rect x="{x0+266}" y="{y0+188}" width="120" height="20" rx="2" fill="#111"/>')
top = ['SCL', 'SDA', 'AREF', 'GND', '13', '12', '~11', '~10', '~9', '8', '7', '~6', '~5', '4', '~3', '2', 'TX 1', 'RX 0']
T = {}
for i, l in enumerate(top):
    x = x0 + 110 + 20 * i if i < 10 else x0 + 314 + 20 * (i - 10)
    T[l] = (x, y0 + 12)
    A(f'<rect x="{x-3.5}" y="{y0+8.5}" width="7" height="7" fill="#3a3d41"/><text class="w" transform="translate({x+3},{y0+30}) rotate(90)" style="font-size:9px;font-weight:700">{l}</text>')
B = {}
for i, l in enumerate(['', 'IOREF', 'RESET', '3.3V', '5V', 'GND', 'GND', 'VIN']):
    x = x0 + 110 + 20 * i
    B.setdefault(l, (x, y0 + 198))
    A(f'<rect x="{x-3.5}" y="{y0+194.5}" width="7" height="7" fill="#3a3d41"/>' + (f'<text class="w" transform="translate({x+3},{y0+180}) rotate(-90)" style="font-size:9px;font-weight:700">{l}</text>' if l else ''))
for i in range(6):
    x = x0 + 276 + 20 * i
    A(f'<rect x="{x-3.5}" y="{y0+194.5}" width="7" height="7" fill="#3a3d41"/><text class="w" transform="translate({x+3},{y0+180}) rotate(-90)" style="font-size:9px;font-weight:700">A{i}</text>')
A(f'<text class="w" x="{x0+300}" y="{y0+88}" text-anchor="middle" style="font-size:9.5px">DIGITAL (PWM ~)</text>')
for k in ('GND', '~9'):
    A(f'<circle cx="{T[k][0]}" cy="{T[k][1]}" r="8.5" fill="none" stroke="{GLOW}" stroke-width="2.2"/>')
# 5V：打叉，不接舵機
bx, by = B['5V']
A(f'<circle cx="{bx}" cy="{by}" r="9" fill="none" stroke="{RED}" stroke-width="2.2"/><path d="M{bx-6} {by-6}L{bx+6} {by+6}M{bx+6} {by-6}L{bx-6} {by+6}" stroke="{RED}" stroke-width="2.4"/>')
A(f'<text x="{bx}" y="{y0+232}" text-anchor="middle" style="fill:{RED};font-weight:700;font-size:12px">Arduino 的 5V 不接舵機（只有程式 3 給電位器用）</text>')
A(f'<text class="s" x="{x0-20}" y="{y0-10}">USB 接電腦 ↓</text>')

# ---------- 杜邦線 ----------
wire(f'M250 70C290 70 {cx(2)} 160 {cx(2)} 232', RED)                       # 1 電池 ＋ → ＋軌
wire(f'M250 120C285 120 {cx(4)} 180 {cx(4)} 250', BLK)                     # 1 電池 − → −軌
wire(f'M{pR[0]} {pR[1]}C{pR[0]} 210 {cx(16)} 212 {cx(16)} 232', RED, 3.5)   # 3 舵機紅 → ＋軌
wire(f'M{pB[0]} {pB[1]}C{pB[0]} 212 {cx(14)} 222 {cx(14)} 250', BRN, 3.5)   # 4 舵機棕 → −軌
wire(f'M{T["GND"][0]} {T["GND"][1]}C{T["GND"][0]} 330 {cx(6)} 300 {cx(6)} 250', BLK)        # 5 GND → −軌
wire(f'M{pO[0]} {pO[1]}C{pO[0]} 330 {T["~9"][0]} 330 {T["~9"][0]} {T["~9"][1]}', ORG, 3.5)  # 6 橘 → ~9

# ---------- 步驟編號與標籤 ----------
num(282, 70, 1); num(282, 136, 1); num(c8 - 30, 150, 2); num(cx(16) + 20, 208, 3); num(cx(14) - 22, 232, 4); num(256, 300, 5); num(T['~9'][0] + 52, 330, 6)
lb(240, 338, 'GND → − 軌（共地）', '#17212b', 'end')
lb(T['~9'][0] + 66, 352, '橘線 → ~9（訊號）', '#b5651d')
lb(cx(16) + 34, 246, '紅 → ＋ 軌', RED); lb(cx(14) - 36, 270, '棕 → − 軌', BRN, 'end')

svg = ''.join(g)
fig = ('  <div class="fig real">' + NL +
       '    <svg viewBox="0 0 900 650" role="img" aria-label="接線放大圖：4 顆鎳氫電池的正負極接到麵包板＋軌與−軌，電解電容長腳插＋軌、白條紋側插−軌；MG996R 的接頭紅線接＋軌、棕線接−軌、橘線接 Arduino 上排的 ~9；Arduino 上排的 GND 接−軌共地；Arduino 下排的 5V 不接舵機。圓圈數字是接線步驟">' + svg + '</svg>' + NL +
       '    <p class="cap"><b>怎麼看這張圖：</b>先找中間的麵包板電源軌：上排 ＋、下排 −，同一排的孔都是通的，所以它是電的「分配站」。電池、電容、舵機的紅棕線都插在這兩排。舵機只有橘色訊號線接到 Arduino，插在上排印著 <code>~9</code> 的孔；Arduino 再從上排的 <code>GND</code> 拉一條線到 − 軌，這就是共地。下排 <code>5V</code> 上的紅叉表示不接舵機。圓圈數字對應下面的接線步驟。電位器（程式 3）的接法見本節後面的放大圖。</p>' + NL +
       '  </div>' + NL)

k = s.index('aria-label="線路圖：外接電源正極接舵機紅線')
a = s.rindex('  <div class="fig">', 0, k)
endmark = '</p>' + NL + '  </div>' + NL
e = s.index(endmark, s.index('<p class="cap">', k)) + len(endmark)
s = s[:a] + fig + s[e:]

def rep(o, n):
    global s
    assert s.count(o) == 1, o
    s = s.replace(o, n)
rep('下面先看「誰接到誰」的線路圖，再看實際擺放的配置圖', '下面先看每條線插在哪個孔的接線放大圖，再看零件擺放的配置圖')
rep('  <div class="prose"><h3>線路圖</h3></div>', '  <div class="prose"><h3>接線放大圖</h3></div>')
rep('<p>上面的線路圖只表示「誰接到誰」。實際接線時零件的樣子與擺放大致如下，', '<p>上面的放大圖看的是每條線插在哪個孔；這張看的是全部零件放在一起的樣子，')
rep('上面的線路圖只寫了「兩側接 5V 與 GND、中間接 A0」，這張把電位器的腳、麵包板和 Arduino 的排母都畫出來。', '上面兩張圖只畫了電位器的位置，這張把電位器的腳、麵包板和 Arduino 的排母放大畫出來。')
rep('// 和線路圖對應：舵機 1 的橘線在 ~9', '// 和接線圖對應：舵機 1 的橘線在 ~9')
if '.fig.real text.lb' not in s:
    rep('.fig.real .lead{', '.fig.real text.lb{font-size:11.5px;font-weight:700;stroke:#eef0f2;stroke-width:4;paint-order:stroke;stroke-linejoin:round}' + NL + '.fig.real .lead{')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
