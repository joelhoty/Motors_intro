# 加強 dc-motor-b01.html「有刷馬達與無刷馬達」一節的無刷馬達原理與控制：
#   原理：定子合成磁場、六步換相互動實驗（含三相逆變器與霍爾碼）、電角度與 KV、無感測器換相、FOC
#   控制：三種控制方式對照、內建驅動器馬達（PWM／DIR／FG）接線與程式、FOC 驅動板、ESC 雙向
# 用法：python -I tools/b01/dc-bldc-control-gen.py dc-motor-b01.html，再重新產生 dc-motor-b01.md
import sys, math
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
NL = '\r\n'
assert 'id="b6-motor"' not in s, '已經加過：先 git checkout dc-motor-b01.html 再執行'

def rep(o, n):
    global s
    assert s.count(o) == 1, o
    s = s.replace(o, n)
def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

# ---------- 模型（Python 端用來產生表格，JS 端用同樣的規則） ----------
AX = {'U': 90, 'V': -30, 'W': 210}
STEPS = [('U', 'V'), ('U', 'W'), ('V', 'W'), ('V', 'U'), ('W', 'U'), ('W', 'V')]
HALL = [30, 150, 270]
def vec(a): return math.cos(math.radians(a)), math.sin(math.radians(a))
FIELD = []
for a, b in STEPS:
    va, vb = vec(AX[a]), vec(AX[b]); FIELD.append(round(math.degrees(math.atan2(va[1] - vb[1], va[0] - vb[0]))))
def hall_code(th): return ''.join('1' if math.cos(math.radians(th - h)) > 0 else '0' for h in HALL)
CODES = [hall_code(F + 90) for F in FIELD]          # 正轉（順時針）時每一步所在區間中央的霍爾碼
assert CODES == ['011', '010', '110', '100', '101', '001'], CODES

# ---------- 互動實驗：馬達 SVG ----------
CX = CY = 150
PCOL = {'U': '#d6b21f', 'V': '#2f9e5b', 'W': '#2f6fb5'}
def pol(r, a): x, y = vec(a); return CX + r * x, CY - r * y
def f(v): return f'{v:.1f}'
M = []
M.append(f'<circle cx="{CX}" cy="{CY}" r="132" style="fill:none;stroke:var(--steel);stroke-width:16"/>')
for ph, a in AX.items():
    for suf, ang in (('', a), ('2', a + 180)):
        rot = 90 - ang
        M.append(f'<g transform="rotate({rot} {CX} {CY})">'
                 f'<rect x="{CX-12}" y="{CY-125}" width="24" height="48" style="fill:var(--steel)"/>'
                 f'<rect x="{CX-24}" y="{CY-78}" width="48" height="6" style="fill:var(--steel)"/>'
                 f'<rect id="b6-c{ph}{suf}" x="{CX-23}" y="{CY-118}" width="46" height="34" rx="3" style="fill:{PCOL[ph]};opacity:.25"/></g>')
        lx, ly = pol(101, ang)
        M.append(f'<text x="{f(lx)}" y="{f(ly+4)}" text-anchor="middle" style="font-size:11px;font-weight:700;fill:#fff">{ph}{"′" if suf else ""}</text>')
        tx, ty = pol(71, ang)
        M.append(f'<text id="b6-t{ph}{suf}" x="{f(tx)}" y="{f(ty+4)}" text-anchor="middle" style="font-size:10px;font-weight:700;fill:var(--ink)"></text>')
M.append(f'<g id="b6-rotor"><circle cx="{CX}" cy="{CY}" r="52" style="fill:var(--south)"/>'
         f'<path d="M{CX} {CY-52}A52 52 0 0 1 {CX} {CY+52}Z" style="fill:var(--north)"/>'
         f'<circle cx="{CX}" cy="{CY}" r="7" style="fill:var(--panel)"/></g>')
M.append('<text id="b6-rn" text-anchor="middle" style="font-size:13px;font-weight:700;fill:#fff">N</text>'
         '<text id="b6-rs" text-anchor="middle" style="font-size:13px;font-weight:700;fill:#fff">S</text>')
M.append(f'<g id="b6-field"><path d="M{CX} {CY}H{CX+44}" style="stroke:var(--copper);stroke-width:5;stroke-linecap:round"/>'
         f'<path d="M{CX+56} {CY}l-14 -8v16z" style="fill:var(--copper)"/></g>')
for i, a in enumerate(HALL):
    x, y = pol(58, a)
    M.append(f'<rect id="b6-h{i+1}" x="{f(x-4)}" y="{f(y-4)}" width="8" height="8" style="fill:var(--plot);stroke:var(--ink);stroke-width:1"/>')
    lx, ly = pol(150, a)
    M.append(f'<text x="{f(lx)}" y="{f(ly+4)}" text-anchor="middle" style="font-size:11px;fill:var(--muted)">H{i+1}</text>')
motor_svg = ('<svg id="b6-motor" viewBox="-6 -6 312 312" class="sq" style="width:100%;height:auto" role="img" '
             'aria-label="無刷馬達六步換相模擬：外圈定子有 U、V、W 三相、共 6 個齒，中間是二極磁鐵轉子，橘色箭頭是定子線圈合成的磁場方向，三個方塊是霍爾感測器 H1、H2、H3">'
             + ''.join(M) + '</svg>')

# ---------- 互動實驗：三相逆變器 SVG ----------
I = []
LX = {'U': 60, 'V': 150, 'W': 240}
I.append('<path d="M24 22H276M24 198H276" style="stroke:var(--ink);stroke-width:2"/>'
         '<text x="20" y="26" text-anchor="end" style="font-size:11px;fill:var(--ink)">+V</text><text x="20" y="202" text-anchor="end" style="font-size:11px;fill:var(--ink)">GND</text>')
I.append('<path id="b6-path" d="" style="fill:none;stroke:var(--copper);stroke-width:7;stroke-opacity:.45;stroke-linecap:round;stroke-linejoin:round"/>')
for ph, x in LX.items():
    I.append(f'<path d="M{x} 22V198" style="stroke:var(--ink);stroke-width:1.5"/>'
             f'<circle cx="{x}" cy="110" r="3.5" style="fill:var(--ink)"/>'
             f'<path d="M{x} 110H{x+22}" style="stroke:{PCOL[ph]};stroke-width:3"/><text x="{x+26}" y="114" style="font-size:12px;font-weight:700;fill:var(--ink)">{ph}</text>')
    for pos, y in (('H', 46), ('L', 138)):
        I.append(f'<rect id="b6-s{ph}{pos}" x="{x-25}" y="{y}" width="50" height="36" rx="4" style="fill:var(--plot);stroke:var(--ink);stroke-width:1.3"/>'
                 f'<text id="b6-l{ph}{pos}" x="{x}" y="{y+22}" text-anchor="middle" style="font-size:11px;font-family:var(--font-mono);fill:var(--ink)">{ph}{pos}</text>')
inv_svg = ('<svg id="b6-inv" viewBox="-16 0 316 214" style="width:100%;height:auto;max-width:420px" role="img" '
           'aria-label="三相逆變器：U、V、W 各有上下兩個開關；上開關接 +V、下開關接 GND。亮起的開關是目前導通的，橘色是電流路徑">'
           + ''.join(I) + '</svg>')

bench = NL.join([
 '  <div class="bench">',
 '    <div class="bench-title"><h3>六步換相實驗</h3><span>二極轉子的簡化模型 · 慢動作</span></div>',
 '    <div>',
 '      ' + motor_svg,
 '      <div class="legend">',
 '        <span><i style="background:#d6b21f"></i>U 相</span><span><i style="background:#2f9e5b"></i>V 相</span><span><i style="background:#2f6fb5"></i>W 相（顏色亮的是正在通電的線圈）</span>',
 '        <span><i style="background:var(--copper)"></i>定子合成磁場</span><span><i style="background:var(--north)"></i>轉子 N 極</span>',
 '        <span>齒尖的 N、S：通電線圈在齒尖產生的磁極</span><span>H1–H3 亮起＝感測器前面是轉子的 N 極（輸出 1）</span>',
 '      </div>',
 '    </div>',
 '    <div>',
 '      <div class="ctl"><div class="ctl-h"><span>三相逆變器（驅動器裡的 6 個開關）</span></div>',
 '        ' + inv_svg + '</div>',
 '      <div class="ctl"><div class="ctl-h"><span>轉向</span></div>',
 '        <div class="seg" id="b6-dir"><button data-v="-1" aria-pressed="true">正轉（順時針）</button><button data-v="1" aria-pressed="false">反轉（逆時針）</button></div></div>',
 '      <div class="ctl"><div class="ctl-h"><label for="b6-duty">PWM 佔空比（決定轉速）</label><output id="b6-duty-o"></output></div>',
 '        <input type="range" id="b6-duty" min="10" max="100" step="5" value="50"></div>',
 '      <div class="seg"><button id="b6-play" aria-pressed="true">播放中</button><button id="b6-next">下一步</button></div>',
 '      <dl class="read">',
 '        <div><dt>步驟</dt><dd id="b6-step">–</dd></div>',
 '        <div><dt>通電</dt><dd id="b6-cur">–</dd></div>',
 '        <div><dt>霍爾 H1 H2 H3</dt><dd id="b6-hall">–</dd></div>',
 '        <div><dt>磁場領先轉子</dt><dd id="b6-lead">–</dd></div>',
 '      </dl>',
 '    </div>',
 '    <p class="how"><b>怎麼看這張圖：</b>先按「下一步」一格一格看。每一步只有兩相通電（例如 U → V），兩組線圈的磁場合成橘色箭頭，'
 '它永遠比轉子的 N 極超前 60°–120°，轉子就一直被往前拉。轉子轉過 60°，霍爾碼變一個位元，驅動器就換下一步，橘色箭頭往前跳 60°。'
 '右邊的逆變器同時顯示：「＋」的那一相是上開關導通（接 +V），「−」的那一相是下開關導通（接 GND），第三相上下都關（不接）。'
 '切到「反轉」：同一個霍爾碼改用電流方向相反的那一步，箭頭改成落後，轉子就倒著轉。拉 PWM 佔空比，轉速跟著變。'
 '這個模型的轉子只有一對磁極，所以六步剛好轉一圈；真實馬達通常有好幾對（見下方的電角度）。</p>',
 '  </div>', ''])

table = NL.join([
 '  <div class="tbl"><table>',
 '    <thead><tr><th>步驟</th><th>U</th><th>V</th><th>W</th><th>電流</th><th>導通的開關</th><th>霍爾 H1 H2 H3（正轉時）</th></tr></thead>',
 '    <tbody>'] +
 [f'      <tr><td>{k+1}</td>' + ''.join(f'<td>{"＋" if ph == a else "−" if ph == b else "不接"}</td>' for ph in 'UVW') +
  f'<td>{a} → {b}</td><td><code>{a}H</code>、<code>{b}L</code></td><td><code>{CODES[k]}</code></td></tr>' for k, (a, b) in enumerate(STEPS)] +
 ['    </tbody></table></div>', ''])

principle = NL.join([
 '  <div class="prose">',
 '    <h3>驅動器怎麼換相：六步換相</h3>',
 '    <p>先看定子怎麼產生磁場。每一相線圈通電後就是一個電磁鐵，電流方向決定齒尖是 N 還是 S。驅動器每次讓兩相通電（一相進、一相出），'
 '兩組線圈的磁場合在一起，指向兩個齒之間的某個方向，這就是<b>定子合成磁場</b>。轉子的磁鐵會被這個磁場拉過去，就像指南針被磁鐵吸著轉。</p>',
 '    <p>如果磁場停著不動，轉子轉到對齊就停了，和有刷馬達沒有換向時一樣。所以驅動器要讓磁場<b>永遠跑在轉子前面</b>：轉子快追上時，就換下一組線圈通電，磁場往前跳 60°。'
 '三相各有「＋、−、不接」三種狀態，能讓轉子一直被往前拉的組合剛好有 6 種，輪完一輪再重來，所以叫<b>六步換相</b>（也叫梯形波驅動）。'
 '磁場超前轉子 90° 時轉矩最大，六步換相讓它在 60°–120° 之間來回。</p>',
 '  </div>', '', bench,
 '  <div class="prose">',
 '    <p>下表是六步的完整內容。「導通的開關」對應實驗右邊的逆變器；霍爾碼是這個模型（H1、H2、H3 相隔 120°）的例子，實際的對應表依感測器的位置而定，要看馬達或驅動器的規格書。</p>',
 '  </div>', table,
 '  <div class="prose">',
 '    <h3>三相逆變器：6 個開關做出「＋、−、不接」</h3>',
 '    <p>驅動器裡負責出力的部分叫<b>三相逆變器</b>，可以看成三個「半橋」：每一相有上、下兩個電晶體開關，上開關把這一相接到 +V，下開關把它接到 GND。'
 '上開關導通就是「＋」，下開關導通就是「−」，兩個都關就是「不接」（浮接）。和 H 橋比較：H 橋是兩個半橋，管一顆有刷馬達的兩端；三相逆變器是三個半橋，管無刷馬達的三條線。</p>',
 '    <ul>',
 '      <li><b>同一相的上下開關絕對不能同時導通</b>：那等於把 +V 直接接到 GND，稱為「直通」或「貫穿」，瞬間大電流會燒掉開關。驅動 IC 在切換時會插入一小段兩個都關的空檔（死區時間）。</li>',
 '      <li><b>調速</b>：導通的那一步裡，讓上開關以 PWM 快速開關，佔空比越大，線圈的平均電壓越高、轉得越快。和有刷馬達用 PWM 調速是同一個道理。</li>',
 '      <li><b>反轉</b>：同一個霍爾碼改用電流方向相反的那一步（例如原本 U → V，改成 V → U），磁場就跑到轉子後面，把它往反方向拉。'
 '模型 ESC 沒有這個功能時，對調馬達任意兩條相線也能反轉，因為那等於把相序倒過來。</li>',
 '    </ul>',
 '    <p>這和有刷馬達的換向器做的是同一件事：轉子轉到哪，就切換到能繼續拉它的那組線圈。差別只在換向器是銅片加碳刷，驅動器是 6 個電晶體加位置感測。</p>',
 '    <h3>電角度與機械角度、KV 值</h3>',
 '    <p>上面的實驗轉子只有一對磁極（一個 N、一個 S），六步剛好轉一圈。真實馬達的轉子通常有好幾對磁極，每經過一對磁極，六步就要重來一次：'
 '轉子有 p 對磁極時，六步只轉了 <code>360° ÷ p</code>。驅動器看的是磁極的位置，所以把六步一輪叫做「一個<b>電週期</b>（360° 電角度）」，和轉軸實際轉的機械角度分開。</p>',
 '    <ul>',
 '      <li>前面橫剖簡圖的 4 極轉子（2 對磁極）：六步轉半圈，一圈要換相 12 次。</li>',
 '      <li>常見的無人機外轉子馬達（例如 12 槽 14 極，7 對磁極）：一圈要換相 42 次。ESC 規格上的轉速上限常用 eRPM（電轉速）表示：<code>eRPM ＝ 實際轉速 × 磁極對數</code>。</li>',
 '    </ul>',
 '    <p>無刷馬達的規格常寫 <b>KV 值</b>，意思是「每伏特的無載轉速」（rpm／V）。例如 1000 KV 的馬達接 7.4 V，無載轉速約 1000 × 7.4 ≈ 7400 rpm；加上負載後會低一些。'
 'KV 其實就是<a href="#dynamics">反電動勢常數</a>的倒數：KV 越高，同樣電壓轉得越快，但每安培產生的轉矩越小（轉矩常數約 <code>9.55 ÷ KV</code> N·m／A）。'
 '所以高 KV 適合小螺旋槳高轉速，低 KV 適合大螺旋槳或直接驅動輪子。</p>',
 '    <h3>沒有霍爾感測器：用反電動勢判斷位置</h3>',
 '    <p>模型用的 ESC 和 3 條線的無人機馬達大多<b>沒有霍爾感測器</b>（無感測器、sensorless）。它利用每一步都有一相「不接」這件事：'
 '不接的那一相沒有電流，線端的電壓就是轉子磁鐵掃過它時感應出來的<a href="#dynamics">反電動勢</a>。這個電壓在一步的中間會穿過電源電壓的一半（過零點），'
 'ESC 偵測到過零點，再等大約 30° 電角度，就換下一步。</p>',
 '    <p>代價是：馬達停著的時候沒有反電動勢，ESC 不知道轉子在哪。啟動時只能先「盲推」，照固定的節奏換相，把轉子帶到夠快、反電動勢夠大，才切換成正常控制。所以無感測器的馬達：</p>',
 '    <ul>',
 '      <li>啟動時可能抖一下、反轉一點點，或發出嗶聲才轉起來。</li>',
 '      <li>很低的轉速轉不穩，帶著重負載起步容易失敗。</li>',
 '    </ul>',
 '    <p>需要從靜止平順起步、低速出大力的用途（遙控攀岩車、電動自行車、機器人輪子）就會選<b>有霍爾感測器</b>的馬達與驅動器。</p>',
 '    <h3>六步換相與正弦驅動（FOC）</h3>',
 '    <p>六步換相的磁場是一格一格跳的（每次 60° 電角度），轉矩會跟著小幅起伏，低速時特別明顯，也是無刷馬達「嗡嗡」高頻聲的來源之一。'
 '另一種做法是讓三相同時通上正弦變化的電流，合成磁場就能平順地連續旋轉，稱為<b>正弦驅動</b>。</p>',
 '    <p>更進一步的是 <b>FOC（磁場導向控制）</b>：驅動器即時量測各相電流與轉子角度，計算後讓定子磁場一直維持在超前轉子 90° 的位置，'
 '直接控制「產生轉矩的那一部分電流」。這樣轉矩平順、安靜、效率高，低速甚至停在某個角度都能控制。電動車、電動自行車、安靜的家電風扇和相機雲台都用這類控制。'
 '代價是需要電流量測與較強的運算，Arduino Uno 只適合小功率的實驗（見下面的方式 3）。</p>',
 '    <h3>完整比較</h3>'])

old_start = '  <div class="prose">' + NL + '    <p>驅動器怎麼換相？最常見的是<b>六步換相</b>'
old_end = '    <h3>完整比較</h3>'
a = s.index(old_start); e = s.index(old_end, a) + len(old_end)
s = s[:a] + principle + s[e:]

# ---------- 控制方式 ----------
ctl_table = NL.join([
 '  <div class="tbl"><table>',
 '    <thead><tr><th>方式</th><th>馬達與驅動器</th><th>Arduino 怎麼控制</th><th>適合</th></tr></thead>',
 '    <tbody>',
 '      <tr><td>1　模型用 ESC</td><td>3 線無刷馬達＋ESC（多半無感測器）</td><td>舵機訊號：<code>Servo</code> 程式庫的 <code>writeMicroseconds()</code></td><td>螺旋槳、遙控車；高轉速、不需要很低速</td></tr>',
 '      <tr><td>2　內建驅動器</td><td>馬達自帶驅動板，或無刷馬達＋霍爾式驅動板</td><td>PWM 腳 <code>analogWrite()</code> 調速、DIR 腳 <code>digitalWrite()</code> 換方向、FG 腳用中斷讀轉速</td><td>機器人輪子、風扇、泵；用法最接近有刷馬達</td></tr>',
 '      <tr><td>3　FOC 驅動板</td><td>雲台馬達（低 KV）＋三相驅動板＋角度感測器</td><td>SimpleFOC 等程式庫，可做速度與角度控制</td><td>需要平順低速或定位的機構</td></tr>',
 '    </tbody></table></div>', ''])
rep('    <h3>用 Arduino 控制無刷馬達（模型用 ESC）</h3>' + NL,
    '    <h3>用 Arduino 控制無刷馬達：三種方式</h3>' + NL +
    '    <p>Arduino 本身不直接切換三相電流，那是驅動器的工作。差別在 Arduino 用什麼訊號告訴驅動器「要多快、往哪轉」：</p>' + NL +
    '  </div>' + NL + ctl_table + '  <div class="prose">' + NL +
    '    <h3>方式 1：模型用 ESC</h3>' + NL)

esc_more = ('    <p>多數無人機用的 ESC 只能單向轉。遙控車用的 ESC 通常可以倒車：中間值（約 1500 µs）是停止，往上是前進、往下是倒車，細節依型號而定。'
            '新的無人機 ESC 也支援 DShot 等數位協定，但用舵機脈波最簡單，Arduino 不需要額外的程式庫。</p>' + NL)
old_b = ('    <p>另一種常見的是<b>內建驅動器的無刷馬達</b>（例如有 5 條線的小型無刷馬達：電源、GND、PWM、方向、轉速回授 FG）。這種接法比較像有刷馬達加上驅動板：'
         'PWM 腳接 <code>analogWrite()</code> 調速、方向腳接數位腳位。腳位定義依型號而定，要看規格書。</p>' + NL)
code2 = '''// 方式 2：內建驅動器的無刷馬達（PWM 調速、DIR 方向、FG 測速）
const int PWM_PIN = 9;          // 調速：接馬達的 PWM 腳
const int DIR_PIN = 8;          // 方向：接馬達的 DIR（或 CW/CCW）腳
const int FG_PIN  = 2;          // 轉速回授：接 FG 腳（Uno 的 D2 可以用中斷）
const int PULSES_PER_REV = 6;   // 轉一圈有幾個 FG 脈波：看規格書（常見是磁極對數或它的 3 倍）

volatile unsigned long fgCount = 0;
void onFG() { fgCount++; }      // 每個 FG 脈波進來一次

void setup() {
  pinMode(DIR_PIN, OUTPUT);
  pinMode(FG_PIN, INPUT_PULLUP);          // FG 多半是開集極輸出，需要上拉
  attachInterrupt(digitalPinToInterrupt(FG_PIN), onFG, FALLING);
  Serial.begin(9600);
  digitalWrite(DIR_PIN, LOW);             // 方向：先停下來才可以改
  analogWrite(PWM_PIN, 80);               // 低速開始測試
}

void loop() {
  static unsigned long last = 0;
  if (millis() - last >= 500) {           // 每 0.5 秒算一次轉速
    last = millis();
    noInterrupts();
    unsigned long n = fgCount;
    fgCount = 0;
    interrupts();
    float rpm = n * 120.0 / PULSES_PER_REV;   // 0.5 秒的脈波數 × 120 ＝ 每分鐘的脈波數
    Serial.println(rpm);
  }
}'''
new_b = NL.join([
 esc_more.rstrip(NL),
 '    <h3>方式 2：內建驅動器的無刷馬達</h3>',
 '    <p>很多小型無刷馬達（常見 5 條線）把三相驅動器做在馬達後面的電路板上，對外只留電源、GND、<b>PWM</b>（調速）、<b>DIR</b>（方向）、<b>FG</b>（轉速回授，每轉固定幾個脈波）。'
 '也有把霍爾式無刷馬達接到獨立驅動板的組合，控制腳一樣是這幾支。這種用法最接近「有刷馬達＋L298N」：Arduino 只送調速和方向，換相在驅動器裡完成。</p>',
 '    <ul>',
 '      <li><b>電源分開、共地</b>：馬達電源接它自己的電池或電源供應器，GND 和 Arduino 的 GND 接在一起，和有刷馬達的規則一樣。</li>',
 '      <li><b>先看規格書的 PWM 規定</b>：有些型號的 PWM 是反相的（低電位＝全速）、有些要求 15–25 kHz 的頻率；Uno 的 <code>analogWrite()</code> 只有約 490 Hz（D5、D6 約 980 Hz），不符合時要改計時器設定。</li>',
 '      <li><b>換方向前先停</b>：高速時直接切換 DIR，馬達會急停反轉，電流很大。先把 PWM 降到 0、等它停下來再切換。</li>',
 '      <li><b>FG 用中斷計數</b>：FG 多半是開集極輸出，用 <code>INPUT_PULLUP</code>。轉速 ＝ 每分鐘的脈波數 ÷ 每轉脈波數，和閉迴路一節的<a href="#control">編碼器測速</a>是同一個方法。</li>',
 '    </ul>',
 '  </div>',
 '<pre class="code">' + esc(code2) + '</pre>',
 '  <div class="prose">',
 '    <p>這支程式沒有在實體上測試過；腳位名稱、PWM 極性與每轉脈波數依型號而定，第一次使用先用低速確認轉向與讀數合理。</p>',
 '    <h3>方式 3：FOC 驅動板與雲台馬達</h3>',
 '    <p>想要無刷馬達慢慢轉、停在指定角度，可以用低 KV 的<b>雲台馬達</b>，搭配小型三相驅動板（例如以 DRV8313 這類晶片做的板子）和磁性角度感測器（例如 AS5600），'
 '在 Arduino 上用 <b>SimpleFOC</b> 程式庫做 FOC 控制。程式裡設定極對數、電源電壓和控制模式（電壓、速度或角度），就能讓它像一顆沒有齒輪的伺服馬達。'
 'Uno 的運算能力只夠小功率、低速的實驗，大功率或高轉速的應用要用更快的微控制器與專用驅動器。</p>',
 ''])
rep(old_b, new_b)

# ---------- 正反轉控制 ----------
code_esc = '''// 正反轉 A：可倒車的雙向 ESC（1500 µs 停止，往上前進、往下倒車）
#include <Servo.h>

Servo esc;
const int ESC_PIN = 9;
const int NEUTRAL = 1500;      // 停止（中間值，依 ESC 校正結果）
const int SPAN = 300;          // 先只用 ±300 µs（約三成油門），確認正常再放寬

int lastSign = 0;              // 上一次的方向：1 前進、-1 倒車、0 停

// power：-100（全速倒車）～ 0（停）～ 100（全速前進）
void setPower(int power) {
  power = constrain(power, -100, 100);
  int sign = (power > 0) - (power < 0);
  if (sign != 0 && lastSign != 0 && sign != lastSign) {
    esc.writeMicroseconds(NEUTRAL);   // 換方向：先回到停止，等馬達停下來
    delay(800);
  }
  esc.writeMicroseconds(NEUTRAL + power * SPAN / 100);
  if (sign != 0) lastSign = sign;
}

void setup() {
  esc.attach(ESC_PIN);
  esc.writeMicroseconds(NEUTRAL);     // 開機先給停止訊號，讓 ESC 完成解鎖
  delay(3000);
}

void loop() {
  setPower(40);   delay(2000);        // 前進
  setPower(0);    delay(1000);
  setPower(-40);  delay(2000);        // 倒車
  setPower(0);    delay(1000);
}'''
code_dir = '''// 正反轉 B：有 DIR 腳的無刷馬達（先減速到停，再切換方向）
const int PWM_PIN = 9, DIR_PIN = 8, FG_PIN = 2;
volatile unsigned long fgCount = 0;
void onFG() { fgCount++; }

int current = 0;               // 目前的速度：-255 ～ 255，正負號代表方向

bool stopped() {               // 200 ms 內沒有 FG 脈波，就當作已經停了
  noInterrupts(); fgCount = 0; interrupts();
  delay(200);
  noInterrupts(); unsigned long n = fgCount; interrupts();
  return n == 0;
}

void setSpeed(int target) {
  target = constrain(target, -255, 255);
  bool flip = (target > 0 && current < 0) || (target < 0 && current > 0);
  if (flip) {
    for (int v = abs(current); v > 0; v -= 5) { analogWrite(PWM_PIN, v); delay(10); }  // 緩減速
    analogWrite(PWM_PIN, 0);
    for (int i = 0; i < 25 && !stopped(); i++) {}   // 最多等 5 秒
    current = 0;
  }
  if (target != 0) digitalWrite(DIR_PIN, target > 0 ? LOW : HIGH);   // 哪個電位是正轉看規格書
  int from = abs(current), to = abs(target);
  int step = from < to ? 5 : -5;
  for (int v = from; v != to && abs(v - to) >= 5; v += step) { analogWrite(PWM_PIN, v); delay(10); }  // 緩加減速
  analogWrite(PWM_PIN, to);
  current = target;
}

void setup() {
  pinMode(DIR_PIN, OUTPUT);
  pinMode(FG_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(FG_PIN), onFG, FALLING);
}

void loop() {
  setSpeed(120);   delay(3000);   // 正轉
  setSpeed(-120);  delay(3000);   // 自動：減速 → 等停 → 換方向 → 加速
  setSpeed(0);     delay(2000);
}'''
rev = NL.join([
 '    <h3 id="bldc-reverse">正反轉控制：原理、控制器與程式</h3>',
 '    <p><b>原理</b>：無刷馬達往哪邊轉，由定子磁場往哪邊跑決定。六步換相實驗裡切到「反轉」就看得到：同一個霍爾碼，驅動器改用電流方向相反的那一步，'
 '磁場從「超前」轉子變成「落後」，轉子就被往反方向拉，整個換相順序倒過來走（1→6→5→4→3→2）。對調馬達任意兩條相線，也等於把相序倒過來，所以同樣會反轉。'
 '和有刷馬達比較：有刷馬達靠 H 橋把兩條線的正負對調；無刷馬達靠驅動器改變換相順序，三條線的正負不必對調。</p>',
 '    <p><b>需要什麼控制器</b>：能不能「用程式」切換正反轉，要看驅動器支不支援。</p>',
 '  </div>',
 '  <div class="tbl"><table>',
 '    <thead><tr><th>驅動器</th><th>能不能用程式反轉</th><th>怎麼做</th></tr></thead>',
 '    <tbody>',
 '      <tr><td>無人機用的單向 ESC</td><td>不能（出廠設定）</td><td>對調任意兩條相線，方向就固定反過來；有些 ESC 可以用設定軟體改成反向或「3D 模式」（雙向，中間值是停止）</td></tr>',
 '      <tr><td>遙控車用的雙向 ESC（有倒車）</td><td>可以</td><td>脈波 1500 µs 停止，大於前進、小於倒車；很多型號從前進直接切到倒車會先當成煞車，要回到中間值再給一次才會倒車</td></tr>',
 '      <tr><td>內建驅動器馬達、霍爾式驅動板</td><td>可以</td><td>切換 DIR 腳的電位；先減速到停再切換</td></tr>',
 '      <tr><td>FOC 驅動板</td><td>可以</td><td>目標速度或角度給負值即可，平順通過零速</td></tr>',
 '      <tr><td>兩線、內建驅動器的無刷馬達（風扇類）</td><td>不能</td><td>轉向在出廠時固定；正負極對調不會反轉，可能燒掉電路（見<a href="#bldc-2wire">只有兩條線的無刷馬達</a>）</td></tr>',
 '    </tbody></table></div>',
 '  <div class="prose">',
 '    <p><b>程式實作</b>的重點只有一個：<b>先停下來，再換方向</b>。高速時直接反向，馬達的反電動勢和電源電壓同方向疊加，電流會衝得很大，可能讓 ESC 或驅動器進入保護、甚至燒毀；機構也會受到很大的衝擊。'
 '下面兩支程式分別對應雙向 ESC 與有 DIR 腳的馬達，都先把速度降到 0、等一下，再往反方向加速。</p>',
 '  </div>',
 '<pre class="code">' + esc(code_esc) + '</pre>',
 '<pre class="code">' + esc(code_dir) + '</pre>',
 '  <div class="prose">',
 '    <p>兩支程式都沒有在實體上測試過。雙向 ESC 的中間值、倒車方式（要不要「點兩下」）依型號而定，先拆掉螺旋槳或讓輪子懸空測試；'
 'DIR 腳哪個電位是正轉、PWM 是否反相，要看馬達的規格書。程式 B 的 <code>setSpeed()</code> 和有刷馬達用 L298N 的 <code>setMotor()</code> 寫法很像，差別只是方向由 DIR 腳決定，而不是 IN1、IN2。</p>',
 ''])
rep('    <h3>該選哪一種</h3>', rev + '    <h3>該選哪一種</h3>')

# ---------- 常見誤會與重點回顧 ----------
rep('      <li>「舵機裡面是無刷馬達」：',
    '      <li>「KV 值越高，馬達越有力」：不對。KV 高代表每伏特轉得快，但每安培的轉矩比較小。大螺旋槳或直接驅動輪子反而要選低 KV。</li>' + NL +
    '      <li>「無刷馬達反轉要買專用的驅動器」：模型 ESC 不能設定方向時，對調馬達任意兩條相線就能反轉。</li>' + NL +
    '      <li>「舵機裡面是無刷馬達」：')
rep('      <li>有刷：2 條線、H 橋。',
    '      <li>六步換相：每次兩相通電，讓定子磁場超前轉子 60°–120°；轉子每轉過 60° 電角度就換一步。驅動器是三個半橋、6 個開關。</li>' + NL +
    '      <li>沒有霍爾感測器的 ESC 用不接那一相的反電動勢判斷位置，所以低速與起步較弱；FOC 用正弦電流讓磁場連續旋轉，平順安靜。</li>' + NL +
    '      <li>有刷：2 條線、H 橋。')

# ---------- 互動實驗的程式（獨立的 script，放在原本的 script 後面） ----------
js = r'''<script>
/* 六步換相實驗（二極轉子簡化模型） */
(()=>{
'use strict';
const $=id=>document.getElementById(id);
if(!$('b6-motor'))return;
const R=Math.PI/180, CX=150, CY=150;
const AX={U:90,V:-30,W:210};
const STEPS=[['U','V'],['U','W'],['V','W'],['V','U'],['W','U'],['W','V']];
const HALL=[30,150,270];
const md=x=>((x%360)+360)%360;
const FIELD=STEPS.map(([a,b])=>Math.atan2(Math.sin(AX[a]*R)-Math.sin(AX[b]*R),Math.cos(AX[a]*R)-Math.cos(AX[b]*R))/R);
const LX={U:60,V:150,W:240};
const S={th:210,dir:-1,duty:0.5,play:!matchMedia('(prefers-reduced-motion: reduce)').matches};
const lead=k=>S.dir<0?md(S.th-FIELD[k]):md(FIELD[k]-S.th);
function pick(){let best=0,bd=1e9;for(let k=0;k<6;k++){const d=Math.abs(lead(k)-90);if(d<bd){bd=d;best=k;}}return best;}
const pt=(r,a)=>[CX+r*Math.cos(a*R),CY-r*Math.sin(a*R)];
function setTxt(id,t){const e=$(id);if(e.textContent!==t)e.textContent=t;}
function draw(){
  const k=pick(),[a,b]=STEPS[k],sg={U:0,V:0,W:0};sg[a]=1;sg[b]=-1;
  for(const ph of 'UVW'){
    const on=sg[ph]!==0;
    $('b6-c'+ph).style.opacity=on?1:.22;$('b6-c'+ph+'2').style.opacity=on?1:.22;
    setTxt('b6-t'+ph,sg[ph]>0?'S':sg[ph]<0?'N':'');setTxt('b6-t'+ph+'2',sg[ph]>0?'N':sg[ph]<0?'S':'');
    for(const pos of 'HL'){const sw=(pos==='H'&&sg[ph]>0)||(pos==='L'&&sg[ph]<0);
      $('b6-s'+ph+pos).style.fill=sw?'var(--good)':'var(--plot)';
      $('b6-l'+ph+pos).style.fill=sw?'var(--panel)':'var(--ink)';
      setTxt('b6-l'+ph+pos,ph+pos+(sw&&pos==='H'?' PWM':''));$('b6-l'+ph+pos).style.fontSize=(sw&&pos==='H')?'9.5px':'11px';}
  }
  $('b6-rotor').setAttribute('transform',`rotate(${-S.th} ${CX} ${CY})`);
  const n=pt(30,S.th),s=pt(30,S.th+180);
  $('b6-rn').setAttribute('x',n[0]);$('b6-rn').setAttribute('y',n[1]+5);
  $('b6-rs').setAttribute('x',s[0]);$('b6-rs').setAttribute('y',s[1]+5);
  $('b6-field').setAttribute('transform',`rotate(${-FIELD[k]} ${CX} ${CY})`);
  let code='';HALL.forEach((h,i)=>{const on=Math.cos((S.th-h)*R)>0;code+=on?'1':'0';
    const e=$('b6-h'+(i+1));e.style.fill=on?'var(--good)':'var(--plot)';});
  const xa=LX[a],xb=LX[b];
  $('b6-path').setAttribute('d',`M${xa} 22V110C${xa} 128 ${xb} 128 ${xb} 110V198`);
  setTxt('b6-step',String(k+1));setTxt('b6-cur',a+' → '+b);setTxt('b6-hall',code.split('').join(' '));
  setTxt('b6-lead',Math.round(lead(k))+'°');
}
const duty=$('b6-duty'),dutyO=$('b6-duty-o');
const fd=()=>{S.duty=+duty.value/100;dutyO.textContent=duty.value+'%';};duty.addEventListener('input',fd);fd();
const play=$('b6-play');
const setPlay=v=>{S.play=v;play.setAttribute('aria-pressed',String(v));play.textContent=v?'播放中':'已暫停';};
play.addEventListener('click',()=>setPlay(!S.play));setPlay(S.play);
$('b6-next').addEventListener('click',()=>{setPlay(false);S.th=md(S.th+S.dir*60);const k=pick();S.th=md(FIELD[k]+(S.dir<0?90:-90));draw();});
const bs=[...$('b6-dir').querySelectorAll('button')];
bs.forEach(btn=>btn.addEventListener('click',()=>{S.dir=+btn.dataset.v;bs.forEach(x=>x.setAttribute('aria-pressed',String(x===btn)));draw();}));
let last=performance.now();
function frame(now){const dt=Math.min(0.05,(now-last)/1000);last=now;
  if(S.play)S.th=md(S.th+S.dir*S.duty*80*dt);
  draw();requestAnimationFrame(frame);}
draw();requestAnimationFrame(frame);
})();
</script>'''
k = s.rindex('</script>') + len('</script>')
s = s[:k] + NL + js.replace('\n', NL) + s[k:]
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
