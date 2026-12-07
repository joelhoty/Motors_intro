# 在 dc-motor-b01.html「無刷馬達：同樣的零件，位置對調」補上：
#   1. 無刷馬達橫剖簡圖（左：三相內轉子；右：只有兩條線的電腦風扇型，驅動器在馬達裡面）
#   2. 「只有正負兩條線的無刷馬達」說明：換向在哪裡做、使用注意、怎麼分辨
# 用法：python -I tools/b01/dc-bldc-xsec-gen.py dc-motor-b01.html（先跑過 dc-bldc-parts-gen.py），再重新產生 dc-motor-b01.md
import sys, math
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
NL = '\r\n'
assert 'id="bldc-2wire"' not in s, '已經加過：先 git checkout dc-motor-b01.html 再依序執行'
assert 'id="bldc-parts"' in s, '先執行 dc-bldc-parts-gen.py'

def rep(o, n):
    global s
    assert s.count(o) == 1, o
    s = s.replace(o, n)

def pol(cx, cy, r, deg):
    a = math.radians(deg); return cx + r * math.cos(a), cy - r * math.sin(a)
def f(v): return f'{v:.1f}'
def sector(cx, cy, r1, r2, a1, a2, cls, style=''):
    """環形扇區，角度以度計、逆時針、0° 在右邊。"""
    x1, y1 = pol(cx, cy, r2, a1); x2, y2 = pol(cx, cy, r2, a2)
    x3, y3 = pol(cx, cy, r1, a2); x4, y4 = pol(cx, cy, r1, a1)
    big = 1 if (a2 - a1) % 360 > 180 else 0
    return (f'<path class="{cls}" style="{style}" d="M{f(x1)} {f(y1)}A{r2} {r2} 0 {big} 0 {f(x2)} {f(y2)}'
            f'L{f(x3)} {f(y3)}A{r1} {r1} 0 {big} 1 {f(x4)} {f(y4)}Z"/>')
def ring(cx, cy, r1, r2, cls, style=''):
    return (f'<path class="{cls}" style="fill-rule:evenodd;{style}" d="M{cx-r2} {cy}A{r2} {r2} 0 1 0 {cx+r2} {cy}A{r2} {r2} 0 1 0 {cx-r2} {cy}Z'
            f'M{cx-r1} {cy}A{r1} {r1} 0 1 0 {cx+r1} {cy}A{r1} {r1} 0 1 0 {cx-r1} {cy}Z"/>')
def tooth(cx, cy, deg, r_in, r_out, w, shoe_w, shoe_r, shoe_t, inward=True):
    """沿半徑方向的齒（畫成直立再旋轉）。inward=True：從 r_out 往內長到 r_in，齒靴在內側。"""
    rot = 90 - deg
    y_out, y_in = cy - r_out, cy - r_in
    g = f'<g transform="rotate({rot} {cx} {cy})">'
    g += f'<rect class="ft" x="{cx-w/2}" y="{min(y_out,y_in)}" width="{w}" height="{abs(y_in-y_out)}"/>'
    ys = cy - shoe_r
    g += f'<rect class="ft" x="{cx-shoe_w/2}" y="{ys - (0 if inward else shoe_t)}" width="{shoe_w}" height="{shoe_t}"/>'
    return g + '</g>'
def coil(cx, cy, deg, r1, r2, w, gap):
    rot = 90 - deg
    y1, y2 = cy - r2, cy - r1
    return (f'<g transform="rotate({rot} {cx} {cy})"><rect class="fc" x="{cx-w/2-gap}" y="{y1}" width="{gap}" height="{y2-y1}"/>'
            f'<rect class="fc" x="{cx+w/2}" y="{y1}" width="{gap}" height="{y2-y1}"/></g>')

G = []
A = G.append
# ---------- 左：三相內轉子 ----------
cx, cy = 220, 200
A(f'<text x="{cx}" y="26" text-anchor="middle" class="b">三相無刷（內轉子）</text>')
A(f'<circle cx="{cx}" cy="{cy}" r="152" style="fill:none;stroke:var(--muted);stroke-width:6"/>')
A(ring(cx, cy, 120, 146, 'ft'))
phases = ['U', 'V', 'W', 'U', 'V', 'W']
pcol = {'U': '#d6b21f', 'V': '#2f9e5b', 'W': '#2f6fb5'}
for k in range(6):
    d = 90 - 60 * k
    A(tooth(cx, cy, d, 84, 121, 22, 44, 84, 7))
    A(coil(cx, cy, d, 90, 116, 22, 11))
    tx, ty = pol(cx, cy, 103, d)
    A(f'<circle cx="{f(tx)}" cy="{f(ty)}" r="8" style="fill:{pcol[phases[k]]}"/><text x="{f(tx)}" y="{f(ty+3.5)}" text-anchor="middle" class="b tw" style="font-size:9.5px">{phases[k]}</text>')
for k, (a1, a2) in enumerate(((45, 135), (135, 225), (225, 315), (315, 405))):
    A(sector(cx, cy, 58, 72, a1 + 2, a2 - 2, 'fn' if k % 2 == 0 else 'fs'))
    lx, ly = pol(cx, cy, 65, (a1 + a2) / 2)
    A(f'<text x="{f(lx)}" y="{f(ly+4)}" text-anchor="middle" class="b tw" style="font-size:11px">{"N" if k % 2 == 0 else "S"}</text>')
A(f'<circle cx="{cx}" cy="{cy}" r="58" class="ft" style="opacity:.75"/><circle cx="{cx}" cy="{cy}" r="10" style="fill:var(--ink)"/>')
for k, d in enumerate((60, 0, -60)):
    hx, hy = pol(cx, cy, 89, d)
    A(f'<rect x="{f(hx-5)}" y="{f(hy-5)}" width="10" height="10" class="fk" style="fill:#1b1b1d;stroke:#fff;stroke-width:.8"/>')
    lx, ly = pol(cx, cy, 168, d)
    A(f'<text x="{f(lx)}" y="{f(ly+4)}" text-anchor="middle" class="s">H{k+1}</text><path class="km" d="M{f(pol(cx,cy,160,d)[0])} {f(pol(cx,cy,160,d)[1])}L{f(hx)} {f(hy)}"/>')
A(f'<text x="{cx}" y="372" text-anchor="middle">外面：3 條相線 U、V、W ＋ 霍爾訊號線</text>')
A(f'<text x="{cx}" y="390" text-anchor="middle" class="s">換向由外接驅動器負責</text>')

# ---------- 右：兩線式（電腦風扇，外轉子） ----------
cx, cy = 650, 200
A(f'<text x="{cx}" y="26" text-anchor="middle" class="b">只有 ＋、− 兩條線（電腦風扇，外轉子）</text>')
A(ring(cx, cy, 136, 150, 'ft', 'opacity:.85'))           # 轉子鋼杯
for k in range(4):
    a1 = 45 + 90 * k
    A(sector(cx, cy, 122, 136, a1 + 2, a1 + 88, 'fn' if k % 2 == 0 else 'fs'))
    lx, ly = pol(cx, cy, 129, a1 + 45)
    A(f'<text x="{f(lx)}" y="{f(ly+4)}" text-anchor="middle" class="b tw" style="font-size:11px">{"N" if k % 2 == 0 else "S"}</text>')
A(f'<circle cx="{cx}" cy="{cy}" r="44" style="fill:var(--good)"/>')       # 電路板
for k in range(4):
    d = 90 * k
    A(tooth(cx, cy, d, 46, 110, 20, 64, 110, 7, inward=False))
    A(coil(cx, cy, d, 54, 100, 20, 12))
A(f'<rect x="{cx-14}" y="{cy+10}" width="28" height="18" rx="2" class="fk" style="fill:#1b1b1d;stroke:#fff;stroke-width:.8"/><text x="{cx}" y="{cy+23}" text-anchor="middle" class="b tw" style="font-size:9px">IC</text>')
A(f'<circle cx="{cx}" cy="{cy}" r="5" style="fill:var(--panel)"/>')
hx, hy = pol(cx, cy, 112, 45)
A(f'<rect x="{f(hx-5)}" y="{f(hy-5)}" width="10" height="10" class="fk" style="fill:#1b1b1d;stroke:#fff;stroke-width:.8"/>')
A(f'<text x="{cx+176}" y="64" text-anchor="end" class="s">霍爾 IC：偵測磁極</text><path class="km" d="M{cx+120} 70L{f(hx+4)} {f(hy-4)}"/>')
A(f'<text x="{cx+176}" y="352" text-anchor="end" class="s">驅動 IC：輪流切換線圈</text><path class="km" d="M{cx+80} 340L{cx+12} {cy+26}"/>')
A(f'<text x="{cx-176}" y="64" class="s">外轉子：磁鐵環＋鋼杯</text><path class="km" d="M{cx-120} 70L{f(pol(cx,cy,140,135)[0])} {f(pol(cx,cy,140,135)[1])}"/>')
A(f'<text x="{cx}" y="372" text-anchor="middle">外面：只有 ＋、− 兩條線</text>')
A(f'<text x="{cx}" y="390" text-anchor="middle" class="s">換向由馬達裡的電路板負責</text>')
A('<path d="M440 30V390" style="stroke:var(--line);stroke-width:1"/>')

svg = ('    <div class="sv"><svg id="bldc-xsec" viewBox="0 0 880 400" style="min-width:720px" role="img" aria-label="無刷馬達的橫剖簡圖。'
       '左：三相內轉子，外圈定子有 6 個齒，線圈依序是 U、V、W、U、V、W，中間轉子表面有 N、S、N、S 四片磁鐵，槽口有 H1、H2、H3 三個霍爾感測器，外面接 3 條相線與霍爾訊號線。'
       '右：電腦風扇型，外轉子，中間不動的定子有 4 個齒與線圈，定子中心是電路板，板上有驅動 IC，槽口有一顆霍爾 IC，外圈轉子是鋼杯內貼磁鐵環；外面只有正負兩條線">'
       + ''.join(G) + '</svg></div>')
how = ('    <p class="how"><b>怎麼看這張圖：</b>兩張都是從出力軸端看進去，灰色是鐵芯、銅色是線圈、紅藍是磁鐵。'
       '左邊是標準的三相無刷馬達：線圈分成 U、V、W 三相，霍爾感測器 H1–H3 坐在槽口量轉子磁極，但它們只負責「報位置」，'
       '真正切換電流的是馬達外面的驅動器，所以要拉出 3 條相線和一組訊號線。'
       '右邊是電腦風扇這類只有兩條線的無刷馬達：線圈在中間不動、磁鐵環在外面轉；霍爾 IC 和驅動 IC 直接做在定子中間的電路板上，'
       '換向在馬達裡面就做完了，外面只剩電源的 ＋、−。</p>')
fig = '  <div class="fig">' + NL + svg + NL + how + NL + '  </div>' + NL + NL

prose_x = ('  <div class="prose">' + NL + '    <p>再從出力軸端看一次橫剖。下圖左邊是標準的三相無刷馬達，右邊是電腦風扇這類外面只有兩條線的無刷馬達。</p>' + NL + '  </div>' + NL + NL)

# 插在縱剖圖之後、對照表之前
tbl_start = '  <div class="tbl"><table>' + NL + '    <thead><tr><th>對照</th><th>有刷（上一張圖）</th><th>無刷（這張圖）</th></tr></thead>'
rep(tbl_start, prose_x + fig + tbl_start.replace('<th>有刷（上一張圖）</th><th>無刷（這張圖）</th>', '<th>有刷</th><th>無刷（三相）</th>'))

two = ('  <div class="prose">' + NL +
 '    <h3 id="bldc-2wire">只有正負兩條線的「無刷馬達」：換向在哪裡做？</h3>' + NL +
 '    <p>手上的直流馬達只有 ＋、− 兩條線，可能是下面兩種之一：</p>' + NL +
 '    <ol>' + NL +
 '      <li><b>其實是有刷馬達</b>：130 型、TT 馬達、玩具馬達、大部分套件附的小馬達都是。換向由馬達後蓋裡的<b>換向器＋碳刷</b>做，也就是上面第一張縱剖圖。兩條線就是兩個碳刷。</li>' + NL +
 '      <li><b>內建驅動器的無刷馬達</b>：電腦風扇、散熱風扇、小型水泵，還有標示「BLDC」「直流無刷」的兩線小馬達。它一樣要換向，只是<b>換向電路做在馬達裡面</b>：'
 '霍爾 IC 偵測轉子磁極轉到哪裡，驅動 IC 依此輪流切換線圈的電流（見上圖右）。外面看起來像有刷馬達，裡面其實是「無刷馬達＋迷你驅動器」。</li>' + NL +
 '    </ol>' + NL +
 '    <p>所以沒有任何直流馬達可以「不換向」：有刷馬達用機械的換向器，無刷馬達用電子電路；差別只在電路放在馬達外面（3 條相線，要接 ESC 或驅動器）還是裡面（2 條線，直接接電源）。</p>' + NL +
 '    <p>內建驅動器的兩線無刷馬達用起來和有刷馬達不一樣：</p>' + NL +
 '    <ul>' + NL +
 '      <li><b>正負極不能對調</b>：裡面是電子電路，接反不會反轉。有防反接保護的只是不轉，沒有保護的可能燒掉驅動 IC。轉向在出廠時就固定了，不能用 H 橋讓它反轉。</li>' + NL +
 '      <li><b>調速</b>：在規格範圍內改變電壓就能改變轉速；電壓太低時驅動 IC 不會啟動。也可以用前面的 MOSFET 低側開關做 PWM，但每次斷電驅動 IC 都要重新啟動，低頻 PWM 時可能會有嗡嗡聲或轉不穩。'
 '3 線風扇多一條轉速訊號線（FG 或 TACH），4 線風扇再多一條 PWM 控制線（通常 25 kHz），調速比較好的做法是用這條線。</li>' + NL +
 '      <li><b>不能用 L298N 控制方向</b>：L298N 對它只能當開關與調速用，反轉那兩個狀態沒有意義。</li>' + NL +
 '    </ul>' + NL +
 '    <p>怎麼分辨手上的兩線馬達是哪一種（不用通電）：</p>' + NL +
 '    <ul>' + NL +
 '      <li><b>短路兩條線再用手轉</b>：有刷馬達會明顯變重，因為轉動時線圈發電、經由短路的線形成電流，產生煞車力（見後面的<a href="#dynamics">反電動勢</a>）；內建驅動器的無刷馬達手感不變，因為線圈和外面的兩條線之間隔著驅動電路。</li>' + NL +
 '      <li><b>用電表量兩條線之間的電阻</b>：有刷馬達量到幾 Ω 到幾十 Ω，慢慢轉動時讀值會跳動（碳刷換到不同的換向片）；內建驅動器的量不到穩定的線圈電阻，紅黑表筆對調後讀值也不一樣。</li>' + NL +
 '      <li><b>看外觀</b>：有刷馬達後蓋上常有兩個小孔或碳刷座；風扇類的無刷馬達通常在中心或背面看得到電路板，標籤上常寫 brushless 或 BLDC。</li>' + NL +
 '    </ul>' + NL +
 '  </div>' + NL + NL)
closing = '  <div class="prose">' + NL + '    <p>無刷馬達的擬真剖面、外轉子型的樣子'
rep(closing, two + closing)
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
