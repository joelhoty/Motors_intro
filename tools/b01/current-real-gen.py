# 在 current-b01.html 加兩張擬真接線圖（原本的邏輯線路圖保留）：
#   1. MOSFET 控制馬達的線路圖後面：麵包板擬真圖（D9），畫法共用 dc-mosfet-gen.py
#   2. 「正確接法」方塊圖後面：L298N、電池、電容、馬達、Arduino 的擬真圖，零件共用 mc-wiring-gen.py
# 用法：python -I tools/b01/current-real-gen.py current-b01.html，再 node tools/html2md.js current-b01.html
# 注意：重跑 current-gen.py 產生 current-b01.html 之後，要再跑一次這支。
import sys, os, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(here, fn))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
dcm = load('dcm', 'dc-mosfet-gen.py')
mcw = load('mcw', 'mc-wiring-gen.py')

p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
NL = '\r\n'
assert 'id="curw1"' not in s, '已經加過擬真圖：先 git checkout current-b01.html 再執行'

# ---------- 圖 1：MOSFET 麵包板（D9） ----------
svg1 = dcm.build(pin='~9', pinl='D9', sid='curw1')
cap1 = ('<p class="cap"><b>實際插在麵包板上</b>：這是上面左格的電路。麵包板同一行（直的 5 孔）內部相通：'
        '第 16 行是閘極 G（220 Ω 從 D9 那一行接過來，10 kΩ 下拉到 − 軌），第 17 行是汲極 D（馬達一腳、二極體沒有環的一端），'
        '第 25 行是 +V（接馬達另一腳和二極體的銀環端），源極 S 接 − 軌。'
        '大電流只走「+ 軌 → 馬達 → MOSFET → − 軌」，D9 那條黃線只送訊號。電池負極和 Arduino 的 GND 接在同一條 − 軌，就是共地。'
        '圓圈數字是建議的接線順序，電池最後才裝。</p>')
fig1 = '  <div class="fig real">' + svg1 + NL + '  ' + cap1 + '</div>' + NL

# ---------- 圖 2：L298N 正確接法 ----------
def fig2():
    v = mcw.V()
    RED, BLK, PUR, GRN, BLU = mcw.RED, mcw.BLK, mcw.PUR, mcw.GRN, mcw.BLU
    HOT = '#f39c3d'
    v.a('<text x="460" y="38" text-anchor="middle" style="font-weight:700">L298N 驅動板</text>')
    P = mcw.l298n(v, 0, 0)
    # 大電流迴路的橘色光暈（先畫，壓在線的下面）
    o1, o2, t12, tg = P['OUT1'], P['OUT2'], P['12V'], P['GND']
    loop = [f'M248 160C272 160 276 {o1[1]} {o1[0]} {o1[1]}', f'M248 188C272 188 276 {o2[1]} {o2[0]} {o2[1]}',
            f'M240 402C250 402 255 400 262 400', f'M302 400C340 400 {t12[0]} 380 {t12[0]} 296',
            f'M240 470C330 470 {tg[0]} 420 {tg[0]} 296']
    for d in loop:
        v.a(f'<path d="{d}" fill="none" stroke="{HOT}" stroke-opacity=".45" stroke-width="16" stroke-linecap="round"/>')
    mcw.tt_motor(v, 'L', P, label='馬達 → OUT1、OUT2')
    # 0.1 µF 陶瓷電容，焊在馬達兩個端子之間
    v.a('<path d="M244 160C258 160 258 166 258 168M244 188C258 188 258 182 258 178" fill="none" stroke="#a9adb3" stroke-width="2"/>'
        '<ellipse cx="262" cy="173" rx="7" ry="9" fill="#d98a2b" stroke="#a5641a"/><text x="262" y="176" text-anchor="middle" style="font-size:6px;fill:#3a2a10">104</text>')
    # 電池與開關
    bp, bm = mcw.battery18650(v, 30, 380, '電池 2 × 18650（7.4 V）', '只供給 L298N 和馬達')
    v.a('<rect x="262" y="390" width="40" height="20" rx="4" fill="#2a2a2d"/><rect x="268" y="395" width="14" height="10" rx="2" fill="#c9ccd1"/>')
    v.wire(f'M{bp[0]} {bp[1]}C250 {bp[1]} 255 400 262 400', RED)
    v.wire(f'M302 400C340 400 {t12[0]} 380 {t12[0]} 296', RED)
    v.wire(f'M{bm[0]} {bm[1]}C330 {bm[1]} {tg[0]} 420 {tg[0]} 296', BLK)
    # 100 µF 電解電容：兩腳和電源線一起鎖進 12V、GND 端子；灰色條紋（−）朝 GND
    cx0 = (t12[0] + tg[0]) / 2
    v.a(f'<path d="M{t12[0]+4} 296V318H{cx0-6}M{tg[0]-4} 296V318H{cx0+6}" fill="none" stroke="#a9adb3" stroke-width="2"/>'
        f'<rect x="{cx0-12}" y="314" width="24" height="34" rx="4" fill="#24407a"/><rect x="{cx0+5}" y="314" width="6" height="34" fill="#b7c3d6"/>'
        f'<text x="{cx0+8}" y="326" text-anchor="middle" style="font-size:8px;fill:#24407a;font-weight:700">−</text>'
        f'<text x="{cx0-3}" y="334" text-anchor="middle" style="font-size:6.5px;fill:#fff">100µF</text>')
    v.a(f'<text x="{P["5V"][0]}" y="322" text-anchor="middle" style="font-size:11px;font-weight:700;fill:#c5352d">不接</text>')
    # Arduino：USB 供電
    T, B = mcw.uno(v, 240, 520)
    v.a('<path d="M224 577C190 577 170 600 150 600H96" fill="none" stroke="#5a5e63" stroke-width="7" stroke-linecap="round"/>'
        '<rect x="40" y="585" width="60" height="30" rx="4" fill="#3a3d41"/><text x="70" y="604" text-anchor="middle" style="font-size:10px;fill:#fff;font-weight:700">USB</text>'
        '<text x="70" y="632" text-anchor="middle" style="font-size:11.5px;fill:#4d5965">接電腦（Arduino 的電）</text>')
    # 共地：L298N GND 端子 → Uno GND
    v.wire(f'M{tg[0]} 296C{tg[0]} 440 {T["GND"][0]} 450 {T["GND"][0]} {T["GND"][1]}', BLK, 3.5)
    for k, (a, b, col) in enumerate((('ENA', '~5', PUR), ('IN1', '7', GRN), ('IN2', '8', BLU))):
        x1, x2 = P[a][0], T[b][0]; cy = 400 + 12 * k
        v.wire(f'M{x1} 296C{x1} {cy} {x2} {cy+40} {x2} {T[b][1]}', col, 3)
    for k in ('GND', '~5', '7', '8'): v.ring(T[k])
    # 標註（數字對應圖下清單的第 1–4 點）
    v.num(40, 362, 1); v.lb(54, 367, '獨立的馬達電源')
    v.num(380, 497, 2); v.lb(366, 502, '共地：只接 GND', '#17212b', 'end')
    v.num(172, 330, 3); v.lb(186, 335, '100 µF：條紋（−）接 GND')
    v.num(282, 140, 4); v.lb(276, 124, '0.1 µF 焊在馬達端子', '#17212b', 'end')
    v.lb(630, 478, '訊號線（杜邦線）：', '#17212b'); v.lb(630, 494, 'ENA→D5、IN1→D7、IN2→D8', '#17212b')
    v.lb(648, 362, '橘色光暈＝大電流迴路', '#b8620a'); v.lb(648, 378, '電池 → L298N → 馬達 → L298N → 電池', '#b8620a')
    v.lb(648, 394, '完全不經過 Arduino', '#b8620a')
    label = ('正確供電的擬真接線圖：兩節 18650 電池正極經開關接 L298N 的 12V 端子，負極接 GND 端子，一顆 100 µF 電解電容的兩腳也鎖在這兩個端子上，條紋負極朝 GND；'
             '馬達接 OUT1、OUT2，馬達兩個端子之間焊一顆 0.1 µF 陶瓷電容；L298N 的 5V 端子不接。Arduino Uno 由 USB 供電，ENA、IN1、IN2 用杜邦線接 D5、D7、D8，'
             'L298N 的 GND 端子再拉一條線到 Arduino 的 GND 共地。橘色光暈標出大電流迴路，不經過 Arduino')
    style = ('<style>#curw2 text.w{fill:#fff;font-family:var(--font-mono);font-size:9px}#curw2 text.wb{fill:#fff;font-weight:700;font-size:22px}'
             '#curw2 text{font-size:12.5px}#curw2 .jw,#curw2 .lead{fill:none;stroke-linecap:round;stroke-linejoin:round}'
             '#curw2 text.lb{font-size:12px;font-weight:700;stroke:#eef0f2;stroke-width:4;paint-order:stroke;stroke-linejoin:round}'
             '#curw2 .num circle{fill:#17212b;stroke:#fff;stroke-width:2}#curw2 .num text{fill:#fff;font-family:var(--font-mono);font-size:12px;font-weight:700;text-anchor:middle}</style>')
    return f'<svg id="curw2" viewBox="0 0 900 740" role="img" aria-label="{label}">' + style + v.out() + '</svg>'
cap2 = ('<p class="cap"><b>實際接起來</b>：這是上面方塊圖的實物版。先看橘色光暈：馬達的大電流只在電池、L298N、馬達之間繞一圈。'
        'Arduino 由 USB 供電，只用三條杜邦線送訊號，再用一條黑線接到 L298N 的 GND 端子共地；L298N 的 5V 端子不接，'
        '兩邊的正極不會碰在一起。圓圈數字對應下面清單的第 1–4 點。</p>')
fig2html = '  <div class="fig real">' + fig2() + NL + '  ' + cap2 + '</div>' + NL

def insert_after_fig(key, html):
    global s
    k = s.index(key); a = s.rindex('<div class="fig', 0, k)
    end = s.index('</p></div>', s.index('<p class="cap">', a)) + len('</p></div>')
    assert s[end:end + 2] == NL
    s = s[:end + 2] + html + s[end + 2:]

def check_cap_layout():
    # 原本的圖是 <div class="fig"><svg…></svg>\r\n  <p class="cap">…</p></div>
    for key in ('aria-label="用 MOSFET 控制馬達的電路', 'aria-label="正確的供電接線方塊圖'):
        k = s.index(key); a = s.rindex('<div class="fig', 0, k)
        c = s.index('<p class="cap">', a); assert c - s.index('</svg>', a) < 20, key
check_cap_layout()
insert_after_fig('aria-label="用 MOSFET 控制馬達的電路', fig1)
insert_after_fig('aria-label="正確的供電接線方塊圖', fig2html)

css = ('.fig.real{background:#eef0f2;border-color:#cfd5db}' + NL + '.fig.real svg text{fill:#17212b}' + NL +
       '.fig.real svg text.s{fill:#4d5965}' + NL + '.fig.real .cap{color:#4d5965}' + NL + '.fig.real .cap b{color:#17212b}' + NL)
if '.fig.real{' not in s:
    o = '.fig .cap b{color:var(--ink)}' + NL
    assert s.count(o) == 1
    s = s.replace(o, o + css)
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
