# 在 dc-motor-b01.html「只需要單向轉」的線路圖後面，加一張麵包板擬真接線圖。
# 用法：python -I tools/b01/dc-mosfet-gen.py dc-motor-b01.html
import sys
NL = '\r\n'
RED, BLK, YEL, ORG = '#d13b30', '#1b1b1d', '#d9a400', '#e07b00'
GLOW = '#ffd34d'
def build(pin='~5', pinl='D5', sid='dcw'):
    """畫麵包板擬真圖，回傳 <div class="sv">…</div>。pin 是 Uno 上排的腳位名稱。"""
    G = []
    A = G.append
    def wire(d, col, w=4.5): A(f'<path class="jw" d="{d}" stroke="{col}" style="stroke-width:{w}"/>')
    def lb(x, y, t, col='#17212b', anchor='start'): A(f'<text class="lb" x="{x}" y="{y}" text-anchor="{anchor}" style="fill:{col}">{t}</text>')
    def ring(x, y): A(f'<circle cx="{x}" cy="{y}" r="6.5" fill="none" stroke="{GLOW}" stroke-width="2"/>')
    def num(x, y, n): A(f'<g class="num"><circle cx="{x}" cy="{y}" r="10"/><text x="{x}" y="{y+4.5}">{n}</text></g>')

    # ---------- 麵包板 ----------
    BX0, BY0, BW, BH = 400, 176, 484, 268
    cx = lambda k: 424 + 14 * (k - 1)          # 第 k 行（1–31）
    ROW = {r: 240 + 14 * i for i, r in enumerate('abcde')}
    ROW.update({r: 322 + 14 * i for i, r in enumerate('fghij')})
    RAIL = {'T+': 194, 'T-': 208, 'B-': 412, 'B+': 426}
    A(f'<rect x="{BX0}" y="{BY0}" width="{BW}" height="{BH}" rx="6" fill="#f7f7f4" stroke="#c9ccd1"/>')
    A(f'<rect x="{BX0}" y="303" width="{BW}" height="6" fill="#e3e4e0"/>')
    for key, y in RAIL.items():
        col = RED if key.endswith('+') else '#2f6fd0'
        ly = y - 9 if key in ('T+', 'B-') else y + 9
        A(f'<path d="M{BX0+14} {ly}H{BX0+BW-14}" stroke="{col}" stroke-width="1.5"/>')
        A(f'<text x="{BX0+8}" y="{y+4}" style="font-size:11px;font-weight:700;fill:{col}">{key[1]}</text>')
        for k in range(1, 32):
            if k % 6 == 0: continue
            A(f'<rect x="{cx(k)-2.5}" y="{y-2.5}" width="5" height="5" rx="1" fill="#9aa0a6"/>')
    for r, y in ROW.items():
        A(f'<text x="{BX0+10}" y="{y+3.5}" style="font-size:9px;fill:#8a8f96">{r}</text>')
        for k in range(1, 32):
            A(f'<rect x="{cx(k)-2.5}" y="{y-2.5}" width="5" height="5" rx="1" fill="#9aa0a6"/>')
    for k in (1, 5, 10, 15, 20, 25, 30):
        A(f'<text x="{cx(k)}" y="229" text-anchor="middle" style="font-size:8.5px;fill:#8a8f96">{k}</text>')
    H = lambda k, r: (cx(k), RAIL[r] if r in RAIL else ROW[r])

    # ---------- Arduino Uno（縮小 0.72） ----------
    UX, UY, SC = 14, 236, 0.72
    U = []
    def uno():
        x0, y0, h = 0, 0, 210
        U.append(f'<rect x="0" y="0" width="480" height="{h}" rx="10" fill="#1d7a9c"/>')
        U.append(f'<rect x="-16" y="34" width="56" height="46" rx="3" fill="#c9ccd1" stroke="#8a8f96"/><rect x="-10" y="140" width="48" height="40" rx="3" fill="#1b1b1d"/>')
        U.append(f'<rect x="250" y="112" width="170" height="28" rx="3" fill="#1b1b1d"/><text class="w" x="335" y="130" text-anchor="middle">ATmega328P</text>')
        U.append(f'<text class="wb" x="62" y="120">UNO</text><text class="w" x="62" y="136">ARDUINO</text>')
        U.append(f'<rect x="100" y="2" width="200" height="20" rx="2" fill="#111"/><rect x="304" y="2" width="160" height="20" rx="2" fill="#111"/>')
        U.append(f'<rect x="100" y="{h-22}" width="160" height="20" rx="2" fill="#111"/><rect x="266" y="{h-22}" width="120" height="20" rx="2" fill="#111"/>')
        T = {}
        for i, l in enumerate(['SCL', 'SDA', 'AREF', 'GND', '13', '12', '~11', '~10', '~9', '8', '7', '~6', '~5', '4', '~3', '2', 'TX 1', 'RX 0']):
            x = 110 + 20 * i if i < 10 else 314 + 20 * (i - 10)
            T[l] = (UX + SC * x, UY + SC * 12)
            U.append(f'<rect x="{x-3.5}" y="8.5" width="7" height="7" fill="#3a3d41"/><text class="w" transform="translate({x+3.5},30) rotate(90)" style="font-size:11px;font-weight:700">{l}</text>')
        for i, l in enumerate(['', 'IOREF', 'RESET', '3.3V', '5V', 'GND', 'GND', 'VIN'] + [f'A{k}' for k in range(6)]):
            x = 110 + 20 * i if i < 8 else 276 + 20 * (i - 8)
            U.append(f'<rect x="{x-3.5}" y="{h-15.5}" width="7" height="7" fill="#3a3d41"/>' + (f'<text class="w" transform="translate({x+3.5},{h-30}) rotate(-90)" style="font-size:11px;font-weight:700">{l}</text>' if l else ''))
        return T
    T = uno()
    A(f'<g transform="translate({UX},{UY}) scale({SC})">' + ''.join(U) + '</g>')

    # ---------- 電池盒 4 × AA ----------
    BTX, BTY = 640, 470
    A(f'<rect x="{BTX}" y="{BTY}" width="230" height="80" rx="7" fill="#222428"/>')
    for k in range(4):
        A(f'<rect x="{BTX+10+54*k}" y="{BTY+12}" width="48" height="56" rx="7" fill="#c3622b"/><rect x="{BTX+10+54*k}" y="{BTY+12}" width="48" height="14" rx="4" fill="#1b1b1d"/><text class="w" x="{BTX+34+54*k}" y="{BTY+52}" text-anchor="middle">AA</text>')
    A(f'<text x="{BTX+115}" y="{BTY+100}" text-anchor="middle" style="font-weight:700">電池盒 4 × AA ＝ 6 V（馬達電源 +V）</text>')
    wire(f'M{BTX+200} {BTY}C{BTX+200} 452 {cx(30)} 452 {cx(30)} {RAIL["B+"]}', RED)
    wire(f'M{BTX+170} {BTY}C{BTX+170} 456 {cx(28)} 440 {cx(28)} {RAIL["B-"]}', BLK)

    # ---------- MOSFET（TO-220，正面朝外，腳由左到右 G D S，插在 f 排第 16–18 行） ----------
    mx = cx(17)
    A(f'<rect x="{mx-24}" y="250" width="48" height="20" rx="2" fill="#b8bcc2" stroke="#8a8f96"/><circle cx="{mx}" cy="260" r="5" fill="#f7f7f4" stroke="#8a8f96"/>')
    A(f'<rect x="{mx-24}" y="268" width="48" height="36" rx="2" fill="#1b1b1d"/><text class="w" x="{mx}" y="285" text-anchor="middle" style="font-size:8px">IRLZ44N</text>')
    for k, l in ((16, 'G'), (17, 'D'), (18, 'S')):
        A(f'<path d="M{cx(k)} 304V{ROW["f"]}" stroke="#b8bcc2" stroke-width="3"/><text class="w" x="{cx(k)}" y="299" text-anchor="middle" style="font-size:8px;font-weight:700">{l}</text>')
        ring(cx(k), ROW['f'])

    def resistor(x1, y1, x2, y2, bands):
        A(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#a9adb3" stroke-width="2.2"/>')
        mxr, myr = (x1 + x2) / 2, (y1 + y2) / 2
        import math
        ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        b = ''.join(f'<rect x="{-11+6*i + (3 if i == 3 else 0)}" y="-5" width="3" height="10" fill="{c}"/>' for i, c in enumerate(bands))
        A(f'<g transform="translate({mxr},{myr}) rotate({ang})"><rect x="-15" y="-5.5" width="30" height="11" rx="5" fill="#e2c99a" stroke="#b89a64"/>{b}</g>')
        ring(x1, y1); ring(x2, y2)

    # ③ 220 Ω：D5 那一行（第 11 行）→ 閘極行（第 16 行），在 g 排
    resistor(*H(11, 'g'), *H(16, 'g'), ('#d13b30', '#d13b30', '#7a4a1e', '#c9a227'))
    # ④ 10 kΩ：閘極行 j 排 → 下方 − 軌
    resistor(*H(16, 'j'), cx(14), RAIL['B-'], ('#7a4a1e', '#1b1b1d', '#e07b00', '#c9a227'))
    # ② S 腳 → − 軌（短黑線）
    wire(f'M{cx(18)} {ROW["j"]}L{cx(19)} {RAIL["B-"]}', BLK, 3.5); ring(*H(18, 'j')); ring(cx(19), RAIL['B-'])
    # ⑤ +V 行：+ 軌 → 第 25 行
    wire(f'M{cx(25)} {RAIL["B+"]}C{cx(25)+18} {RAIL["B+"]-8} {cx(25)+18} {ROW["j"]+6} {cx(25)} {ROW["j"]}', RED, 3.5); ring(*H(25, 'j')); ring(cx(25), RAIL['B+'])
    # ⑤ 飛輪二極體 1N5819：陽極在 D 行（第 17 行 g 排），陰極（銀色環）在 +V 行（第 25 行 g 排）
    dx1, dx2, dy = cx(17), cx(25), ROW['g']
    A(f'<path d="M{dx1} {dy}H{dx2}" stroke="#a9adb3" stroke-width="2.2"/>')
    dm = (dx1 + dx2) / 2
    A(f'<rect x="{dm-20}" y="{dy-6.5}" width="40" height="13" rx="3" fill="#1b1b1d"/><rect x="{dm+12}" y="{dy-6.5}" width="5" height="13" fill="#c9ccd1"/>')
    ring(dx1, dy); ring(dx2, dy)

    # ---------- 馬達（130 型，銀色外殼） ----------
    MX, MY = 560, 30
    A(f'<rect x="{MX}" y="{MY}" width="150" height="80" rx="16" fill="#c7cbd0" stroke="#8a8f96"/><rect x="{MX+150}" y="{MY+12}" width="22" height="56" rx="6" fill="#e9e2cf" stroke="#9aa0a6"/>')
    A(f'<rect x="{MX-26}" y="{MY+36}" width="28" height="8" rx="2" fill="#9aa0a6"/><text x="{MX+75}" y="{MY+46}" text-anchor="middle" style="font-weight:700;fill:#3a3d41">DC 馬達</text>')
    A(f'<rect x="{MX+168}" y="{MY+18}" width="10" height="8" fill="#c9a227"/><rect x="{MX+168}" y="{MY+54}" width="10" height="8" fill="#c9a227"/>')
    A(f'<text x="{MX+186}" y="{MY+26}" style="font-size:11px;fill:{RED};font-weight:700">+</text>')
    wire(f'M{MX+178} {MY+22}C{MX+230} {MY+22} {cx(25)} 160 {cx(25)} {ROW["h"]}', RED, 3)
    wire(f'M{MX+178} {MY+58}C{MX+200} {MY+58} {cx(20)+10} 150 {cx(20)} 240C{cx(20)-4} 300 {cx(17)} 300 {cx(17)} {ROW["h"]}', BLK, 3)
    ring(*H(25, 'h')); ring(*H(17, 'h'))

    # ---------- Arduino 的兩條線 ----------
    d5, gnd = T[pin], T['GND']
    wire(f'M{d5[0]} {d5[1]}C{d5[0]} 150 {cx(11)} 150 {cx(11)} {ROW["i"]}', YEL, 3.5)
    wire(f'M{gnd[0]} {gnd[1]}C{gnd[0]} 130 {BX0-30} 140 {BX0-30} 300C{BX0-30} 400 {cx(3)} {RAIL["B-"]-26} {cx(3)} {RAIL["B-"]}', BLK, 3.5)
    A(f'<circle cx="{d5[0]}" cy="{d5[1]}" r="7" fill="none" stroke="{GLOW}" stroke-width="2"/><circle cx="{gnd[0]}" cy="{gnd[1]}" r="7" fill="none" stroke="{GLOW}" stroke-width="2"/>')
    ring(*H(11, 'i')); ring(cx(3), RAIL['B-'])

    # ---------- 標註 ----------
    ring(cx(30), RAIL['B+']); ring(cx(28), RAIL['B-'])
    num(cx(13)-4, 270, 1); lb(cx(13)-18, 275, 'IRLZ44N：G D S 插第 16–18 行', '#17212b', 'end')
    A(f'<text x="{cx(20)+2}" y="{RAIL["B-"]-10}" style="font-size:10px;fill:#4d5965">S → − 軌</text>')
    num(cx(13)-2, ROW['g']-16, 2); lb(cx(9), ROW['g']-12, '220 Ω', '#17212b', 'end')
    num(cx(12), RAIL['B-']+30, 3); lb(cx(12)+14, RAIL['B-']+35, '10 kΩ 下拉到 GND')
    num(cx(21), ROW['g']-18, 4); lb(cx(21)+14, ROW['g']-13, '1N5819：銀環朝 +V')
    num(MX-40, MY+12, 5); lb(MX-54, MY+17, '馬達：+ 接 +V 行，另一腳接 D 行', '#17212b', 'end')
    num(186, 140, 6); lb(200, 145, f'{pinl}（PWM）→ 220 Ω')
    num(64, 190, 7); lb(78, 195, 'Uno GND → − 軌（共地）')
    num(BTX-20, BTY+28, 8); lb(BTX-34, BTY+33, '電池：+ 接 + 軌，− 接 − 軌（最後才裝電池）', '#17212b', 'end')

    style = ('<style>#dcw text.w{fill:#fff;font-family:var(--font-mono);font-size:9px}#dcw text.wb{fill:#fff;font-weight:700;font-size:22px}'
             '#dcw text{font-size:12.5px}#dcw .jw{fill:none;stroke-linecap:round;stroke-linejoin:round}'
             '#dcw text.lb{font-size:12px;font-weight:700;stroke:#eef0f2;stroke-width:4;paint-order:stroke;stroke-linejoin:round}'
             '#dcw .num circle{fill:#17212b;stroke:#fff;stroke-width:2}#dcw .num text{fill:#fff;font-family:var(--font-mono);font-size:12px;font-weight:700;text-anchor:middle}</style>')
    label = ('單向驅動電路的麵包板擬真接線圖：IRLZ44N MOSFET 插在麵包板，G、D、S 三腳各佔一行；Arduino D5 經 220 Ω 電阻接到 G，G 另用 10 kΩ 電阻下拉到 − 軌；'
             'S 接 − 軌；馬達一腳接 D、另一腳接 +V；1N5819 二極體陽極接 D、有銀環的陰極接 +V；4 顆 AA 電池的正負極接下方的 + 軌與 − 軌，Arduino 的 GND 也接 − 軌共地')
    svg = f'<div class="sv"><svg id="{sid}" viewBox="0 0 900 590" style="min-width:760px" role="img" aria-label="{label}">' + style + ''.join(G) + '</svg></div>'
    return svg.replace('#dcw', '#' + sid).replace('Arduino D5 ', f'Arduino {pinl} ')

if __name__ == '__main__':
    p = sys.argv[1]
    s = open(p, encoding='utf-8', newline='').read()
    svg = build()
    how = ('<p class="how"><b>怎麼看這張圖：</b>麵包板上同一行（直的一排 5 孔）內部相通，所以零件的腳插在同一行就等於接在一起。'
           '對照上面的線路圖：第 16 行是閘極 G（220 Ω 和 10 kΩ 都接這行），第 17 行是汲極 D（馬達的一腳、二極體沒有環的那一端），第 25 行是 +V（從 + 軌拉過來，接馬達另一腳和二極體的銀環端）。'
           '源極 S 直接接 − 軌。電池負極和 Arduino 的 GND 都接在同一條 − 軌上，這就是共地。'
           '馬達電流只走「+ 軌 → 第 25 行 → 馬達 → 第 17 行 → MOSFET → − 軌」，完全不經過 Arduino。'
           '圓圈數字是建議的接線順序：先插零件（①–⑤），再接 Arduino（⑥⑦），全部檢查過才接上電池（⑧）。黃色圈是用到的孔。零件：IRLZ44N（邏輯電位型 N-MOSFET）、220 Ω（紅紅棕金）、10 kΩ（棕黑橙金）、1N5819。</p>')
    fig = '  <div class="fig real">' + NL + '    ' + svg + NL + '    ' + how + NL + '  </div>' + NL + NL

    assert 'id="dcw"' not in s, '已經加過擬真圖：先 git checkout dc-motor-b01.html 再執行'
    anchor = '  <div class="prose">' + NL + '    <p>實作時 MOSFET 的閘極（G）'
    assert s.count(anchor) == 1
    old_p = '讓 Arduino 開機前閘極不會浮動（數值為常見典型值）。也要選「邏輯電位」型的 MOSFET，5 V 的閘極電壓就能完全導通。</p>'
    assert s.count(old_p) == 1
    # 把說明電阻的段落移到擬真圖前面，擬真圖緊接在後
    k = s.index(anchor); e = s.index(old_p, k) + len(old_p)
    para = s[k + len('  <div class="prose">' + NL):e]
    s = s[:k] + '  <div class="prose">' + NL + para + NL + '    <p>下圖把這張線路圖插到麵包板上，包含這兩顆電阻。</p>' + NL + '  </div>' + NL + NL + fig + '  <div class="prose">' + s[e:]
    open(p, 'w', encoding='utf-8', newline='').write(s)
    print('ok')
