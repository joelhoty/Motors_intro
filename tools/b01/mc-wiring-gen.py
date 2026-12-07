# 把 motor-controllers-b01.html 的三張接線圖換成擬真圖：L298N 接線、PCA9685 接線、兩塊一起用。
# 用法：python -I gen_mcwire.py motor-controllers-b01.html
import sys
NL = '\r\n'
RED, BLK, ORG, PUR, GRN, BLU, BRN, YEL, GRY = '#d13b30', '#1b1b1d', '#e07b00', '#8a4fc7', '#2e9b4f', '#2f6fd0', '#9a5b2a', '#d9a400', '#7d8790'
GLOW = '#ffd34d'

class V:
    def __init__(self): self.g = []
    def a(self, x): self.g.append(x)
    def wire(self, d, col, w=4.5): self.a(f'<path class="jw" d="{d}" stroke="{col}" style="stroke-width:{w};stroke-linejoin:round"/>')
    def num(self, x, y, n): self.a(f'<g class="num"><circle cx="{x}" cy="{y}" r="11"/><text x="{x}" y="{y+4.5}">{n}</text></g>')
    def lb(self, x, y, t, col='#17212b', anchor='start'): self.a(f'<text class="lb" x="{x}" y="{y}" text-anchor="{anchor}" style="fill:{col}">{t}</text>')
    def ring(self, pt): self.a(f'<circle cx="{pt[0]}" cy="{pt[1]}" r="8.5" fill="none" stroke="{GLOW}" stroke-width="2.2"/>')
    def out(self): return ''.join(self.g)

def uno(v, x0, y0):
    """Arduino Uno（數位排針在上，排針間距 20）。回傳 (上排, 下排) 孔座標。"""
    h = 210
    v.a(f'<rect x="{x0}" y="{y0}" width="480" height="{h}" rx="10" fill="#1d7a9c"/>')
    v.a(f'<rect x="{x0-16}" y="{y0+34}" width="56" height="46" rx="3" fill="#c9ccd1" stroke="#8a8f96"/><rect x="{x0-10}" y="{y0+140}" width="48" height="40" rx="3" fill="#1b1b1d"/>')
    v.a(f'<rect x="{x0+250}" y="{y0+112}" width="170" height="28" rx="3" fill="#1b1b1d"/><text class="w" x="{x0+335}" y="{y0+130}" text-anchor="middle">ATmega328P</text>')
    v.a(f'<text class="wb" x="{x0+62}" y="{y0+120}">UNO</text><text class="w" x="{x0+62}" y="{y0+136}">ARDUINO</text>')
    v.a(f'<rect x="{x0+100}" y="{y0+2}" width="200" height="20" rx="2" fill="#111"/><rect x="{x0+304}" y="{y0+2}" width="160" height="20" rx="2" fill="#111"/>')
    v.a(f'<rect x="{x0+100}" y="{y0+h-22}" width="160" height="20" rx="2" fill="#111"/><rect x="{x0+266}" y="{y0+h-22}" width="120" height="20" rx="2" fill="#111"/>')
    top = ['SCL', 'SDA', 'AREF', 'GND', '13', '12', '~11', '~10', '~9', '8', '7', '~6', '~5', '4', '~3', '2', 'TX 1', 'RX 0']
    T = {}
    for i, l in enumerate(top):
        x = x0 + 110 + 20 * i if i < 10 else x0 + 314 + 20 * (i - 10)
        T[l] = (x, y0 + 12)
        v.a(f'<rect x="{x-3.5}" y="{y0+8.5}" width="7" height="7" fill="#3a3d41"/><text class="w" transform="translate({x+3},{y0+30}) rotate(90)" style="font-size:9px;font-weight:700">{l}</text>')
    B = {}
    for i, l in enumerate(['', 'IOREF', 'RESET', '3.3V', '5V', 'GND', 'GND2', 'VIN'] + [f'A{k}' for k in range(6)]):
        x = x0 + 110 + 20 * i if i < 8 else x0 + 276 + 20 * (i - 8)
        B[l] = (x, y0 + h - 12)
        txt = 'GND' if l == 'GND2' else l
        v.a(f'<rect x="{x-3.5}" y="{y0+h-15.5}" width="7" height="7" fill="#3a3d41"/>' + (f'<text class="w" transform="translate({x+3},{y0+h-30}) rotate(-90)" style="font-size:9px;font-weight:700">{txt}</text>' if l else ''))
    v.a(f'<text class="w" x="{x0+300}" y="{y0+88}" text-anchor="middle" style="font-size:9.5px">DIGITAL (PWM ~)</text>')
    return T, B

def l298n(v, dx, dy):
    """L298N 模組（散熱片朝上），板子左上角在 (300+dx, 50+dy)。回傳各端子座標。"""
    X = lambda x: x + dx; Y = lambda y: y + dy
    v.a(f'<rect x="{X(300)}" y="{Y(50)}" width="320" height="252" rx="6" fill="#c0392b"/>')
    for x, y in ((312, 62), (608, 62), (312, 290), (608, 290)):
        v.a(f'<circle cx="{X(x)}" cy="{Y(y)}" r="5" fill="#eef0f2"/>')
    v.a(f'<rect x="{X(400)}" y="{Y(58)}" width="120" height="84" rx="3" fill="#1b1b1d"/>' + ''.join(f'<rect x="{X(406+12*i)}" y="{Y(62)}" width="6" height="76" fill="#3a3a3e"/>' for i in range(9)))
    v.a(f'<rect x="{X(420)}" y="{Y(150)}" width="80" height="22" rx="2" fill="#1b1b1d"/><text class="w" x="{X(460)}" y="{Y(165)}" text-anchor="middle">L298N</text>')
    v.a(f'<rect x="{X(284)}" y="{Y(148)}" width="34" height="94" rx="3" fill="#2a6cc4"/><rect x="{X(602)}" y="{Y(148)}" width="34" height="94" rx="3" fill="#2a6cc4"/>')
    P = {}
    for x, names in ((301, ('OUT1', 'OUT2')), (619, ('OUT3', 'OUT4'))):
        for y, n in zip((172, 218), names):
            P[n] = (X(x), Y(y))
            v.a(f'<circle cx="{X(x)}" cy="{Y(y)}" r="10" fill="#d9dce0" stroke="#8a8f96"/><path d="M{X(x)-6} {Y(y)}H{X(x)+6}" stroke="#8a8f96" stroke-width="2"/>')
    v.a(f'<text class="w" x="{X(324)}" y="{Y(176)}">OUT1</text><text class="w" x="{X(324)}" y="{Y(222)}">OUT2</text><text class="w" x="{X(596)}" y="{Y(176)}" text-anchor="end">OUT3</text><text class="w" x="{X(596)}" y="{Y(222)}" text-anchor="end">OUT4</text>')
    v.a(f'<rect x="{X(330)}" y="{Y(268)}" width="114" height="36" rx="3" fill="#2a6cc4"/>')
    for x, l in ((350, '12V'), (387, 'GND'), (424, '5V')):
        P[l] = (X(x), Y(286))
        v.a(f'<circle cx="{X(x)}" cy="{Y(286)}" r="10" fill="#d9dce0" stroke="#8a8f96"/><path d="M{X(x)} {Y(280)}V{Y(292)}" stroke="#8a8f96" stroke-width="2"/><text class="w" x="{X(x)}" y="{Y(262)}" text-anchor="middle">{l}</text>')
    v.a(f'<rect x="{X(384)}" y="{Y(206)}" width="16" height="30" rx="2" fill="#1b1b1d"/><text class="w" x="{X(406)}" y="{Y(218)}">5V-EN</text><text class="w" x="{X(406)}" y="{Y(230)}">保留</text>')
    v.a(f'<rect x="{X(464)}" y="{Y(276)}" width="144" height="20" rx="2" fill="#1b1b1d"/>')
    for l, x in (('ENA', 476), ('IN1', 500), ('IN2', 524), ('IN3', 548), ('IN4', 572), ('ENB', 596)):
        P[l] = (X(x), Y(286))
        v.a(f'<rect x="{X(x)-3.5}" y="{Y(282.5)}" width="7" height="7" fill="#d6b21f"/><text class="w" x="{X(x)}" y="{Y(250)}" text-anchor="middle" style="font-size:8.5px">{l}</text>')
    for x in (476, 596):
        v.a(f'<rect x="{X(x)-7}" y="{Y(256)}" width="14" height="14" fill="#1b1b1d"/><rect x="{X(x)-3.5}" y="{Y(259.5)}" width="7" height="7" fill="#d6b21f"/>'
            f'<rect x="{X(x)-10}" y="{Y(253)}" width="20" height="45" rx="3" fill="none" stroke="{GLOW}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    v.a(f'<text class="w" x="{X(520)}" y="{Y(198)}" text-anchor="middle" style="font-size:10px">ENA、ENB 的跳線帽拔掉</text><text class="w" x="{X(520)}" y="{Y(212)}" text-anchor="middle" style="font-size:10px">杜邦線插下面那根</text>')
    return P

def tt_motor(v, side, P, dy=0, label=''):
    if side == 'L':
        v.a(f'<rect x="40" y="{110+dy}" width="30" height="140" rx="6" fill="#1b1b1d"/><rect x="72" y="{140+dy}" width="118" height="70" rx="5" fill="#f1c232" stroke="#c99b12"/><rect x="190" y="{150+dy}" width="50" height="50" rx="6" fill="#e6e8ea" stroke="#9aa0a6"/>'
              f'<rect x="240" y="{156+dy}" width="8" height="8" fill="#c9a227"/><rect x="240" y="{184+dy}" width="8" height="8" fill="#c9a227"/>')
        v.wire(f'M248 {160+dy}C272 {160+dy} 276 {P["OUT1"][1]} {P["OUT1"][0]} {P["OUT1"][1]}', RED, 3.5)
        v.wire(f'M248 {188+dy}C272 {188+dy} 276 {P["OUT2"][1]} {P["OUT2"][0]} {P["OUT2"][1]}', BLK, 3.5)
        v.a(f'<text x="140" y="{96+dy}" text-anchor="middle">{label}</text>')
    else:
        v.a(f'<rect x="830" y="{110+dy}" width="30" height="140" rx="6" fill="#1b1b1d"/><rect x="710" y="{140+dy}" width="118" height="70" rx="5" fill="#f1c232" stroke="#c99b12"/><rect x="660" y="{150+dy}" width="50" height="50" rx="6" fill="#e6e8ea" stroke="#9aa0a6"/>'
              f'<rect x="652" y="{156+dy}" width="8" height="8" fill="#c9a227"/><rect x="652" y="{184+dy}" width="8" height="8" fill="#c9a227"/>')
        v.wire(f'M652 {160+dy}C628 {160+dy} 624 {P["OUT3"][1]} {P["OUT3"][0]} {P["OUT3"][1]}', RED, 3.5)
        v.wire(f'M652 {188+dy}C628 {188+dy} 624 {P["OUT4"][1]} {P["OUT4"][0]} {P["OUT4"][1]}', BLK, 3.5)
        v.a(f'<text x="760" y="{96+dy}" text-anchor="middle">{label}</text>')

def battery18650(v, x, y, label, sub):
    v.a(f'<rect x="{x}" y="{y}" width="210" height="112" rx="8" fill="#222428"/>'
        f'<rect x="{x+14}" y="{y+14}" width="150" height="38" rx="9" fill="#2a8f9e"/><rect x="{x+164}" y="{y+26}" width="8" height="14" rx="2" fill="#c9ccd1"/><text class="w" x="{x+89}" y="{y+37}" text-anchor="middle">18650 3.7 V</text>'
        f'<rect x="{x+22}" y="{y+60}" width="150" height="38" rx="9" fill="#2a8f9e"/><rect x="{x+14}" y="{y+72}" width="8" height="14" rx="2" fill="#c9ccd1"/><text class="w" x="{x+97}" y="{y+83}" text-anchor="middle">18650 3.7 V</text>'
        f'<text x="{x+105}" y="{y+132}" text-anchor="middle">{label}</text><text class="s" x="{x+105}" y="{y+149}" text-anchor="middle">{sub}</text>')
    return (x + 210, y + 22), (x + 210, y + 90)

def pca(v, ox, oy, chan_top=False):
    """PCA9685 板。chan_top=True 時把板子轉 180°（舵機排針在上緣、綠色端子在下緣），文字保持正向。"""
    w, h = 420, 170
    v.a(f'<rect x="{ox}" y="{oy}" width="{w}" height="{h}" rx="6" fill="#2353a8"/>')
    for x, y in ((ox + 10, oy + 10), (ox + w - 10, oy + 10), (ox + 10, oy + h - 10), (ox + w - 10, oy + h - 10)):
        v.a(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#eef0f2"/>')
    P = {}
    names = ['GND', 'OE', 'SCL', 'SDA', 'VCC', 'V+']
    y_start = oy + 40 if not chan_top else oy + 30
    for side, x in (('L', ox + 22), ('R', ox + w - 22)):
        v.a(f'<rect x="{x-7}" y="{y_start-10}" width="14" height="{18*6+2}" rx="2" fill="#111"/>')
        for i, n in enumerate(names):
            y = y_start + 18 * i
            if side == 'L': P[n] = (x, y)
            v.a(f'<rect x="{x-3.5}" y="{y-3.5}" width="7" height="7" fill="{"#d6b21f" if side == "L" else "#8a8f96"}"/>')
            if side == 'L': v.a(f'<text class="w" x="{x+12}" y="{y+3}">{n}</text>')
        if side == 'R': v.a(f'<text class="w" x="{x-12}" y="{y_start+3}" text-anchor="end" style="font-size:8.5px">串接用</text>')
    v.a(f'<rect x="{ox+190}" y="{oy+(62 if not chan_top else 70)}" width="80" height="38" rx="3" fill="#1b1b1d"/><text class="w" x="{ox+230}" y="{oy+(85 if not chan_top else 93)}" text-anchor="middle">PCA9685</text>')
    # 綠色端子
    ty = oy - 12 if not chan_top else oy + h - 16
    v.a(f'<rect x="{ox+196}" y="{ty}" width="70" height="28" rx="3" fill="#2f9e5a"/>')
    for k, n in enumerate(('V+', 'GND')):
        x = ox + 213 + 36 * k; P['T' + n] = (x, ty + 14)
        v.a(f'<circle cx="{x}" cy="{ty+14}" r="8.5" fill="#d9dce0" stroke="#8a8f96"/><path d="M{x} {ty+9}V{ty+19}" stroke="#8a8f96" stroke-width="2"/>')
        v.a(f'<text class="w" x="{x}" y="{(ty+38) if not chan_top else (ty-6)}" text-anchor="middle">{n}</text>')
    # 16 組舵機排針
    rows = [('PWM', '#d6b21f'), ('V+', '#d13b30'), ('GND', '#1b1b1d')]
    ys = [oy + h - 46, oy + h - 32, oy + h - 18] if not chan_top else [oy + 18, oy + 32, oy + 46]
    xs = [ox + 112 + 17 * k + 6 * (k // 4) for k in range(16)]
    v.a(f'<rect x="{xs[0]-8}" y="{ys[0]-8 if not chan_top else ys[0]-8}" width="{xs[-1]-xs[0]+16}" height="44" rx="2" fill="#111"/>')
    for (n, col), y in zip(rows, ys):
        v.a(f'<text class="w" x="{xs[0]-12}" y="{y+3}" text-anchor="end" style="font-size:8px">{n}</text>')
        for k, x in enumerate(xs):
            v.a(f'<rect x="{x-3}" y="{y-3}" width="6" height="6" fill="{col if col != "#1b1b1d" else "#5a5e63"}"/>')
            P[(k, n)] = (x, y)
    ny = ys[0] - 12 if not chan_top else ys[2] + 18
    for k, x in enumerate(xs):
        v.a(f'<text class="w" x="{x}" y="{ny}" text-anchor="middle" style="font-size:8px">{k}</text>')
    return P

def servo_small(v, x, y, label):
    v.a(f'<rect x="{x-14}" y="{y+18}" width="148" height="11" rx="3" fill="#2a2a2d"/><rect x="{x}" y="{y}" width="120" height="54" rx="5" fill="#18181a"/>'
        f'<circle cx="{x+30}" cy="{y+16}" r="9" fill="#d9dce0"/><text class="wb" x="{x+76}" y="{y+36}" text-anchor="middle" style="font-size:12px">{label}</text>')

def fig_frame(svg, vb, label):
    return f'<svg viewBox="{vb}" role="img" aria-label="{label}">' + svg + '</svg>'

# ================= 圖 1：L298N 接兩顆 TT 馬達 =================
def fig1():
    v = V()
    v.a('<text x="460" y="38" text-anchor="middle" style="font-weight:700">L298N 模組（散熱片朝上）</text>')
    P = l298n(v, 0, 0)
    tt_motor(v, 'L', P, label='馬達 A → OUT1、OUT2'); tt_motor(v, 'R', P, label='馬達 B → OUT3、OUT4')
    bp, bm = battery18650(v, 30, 330, '電池：2 節 18650 串聯，7.4 V', '開關先關著，最後才打開')
    # 開關
    v.a('<rect x="262" y="340" width="40" height="20" rx="4" fill="#2a2a2d"/><rect x="268" y="345" width="14" height="10" rx="2" fill="#c9ccd1"/>')
    v.wire(f'M{bp[0]} {bp[1]}C250 {bp[1]} 255 350 262 350', RED)
    v.wire(f'M302 350C340 350 {P["12V"][0]} 330 {P["12V"][0]} 296', RED)
    v.wire(f'M{bm[0]} {bm[1]}C330 {bm[1]} {P["GND"][0]} 380 {P["GND"][0]} 296', BLK)
    T, B = uno(v, 240, 500)
    v.wire(f'M{P["GND"][0]} 296C{P["GND"][0]} 420 {T["GND"][0]} 430 {T["GND"][0]} {T["GND"][1]}', BLK)
    v.wire(f'M{P["5V"][0]} 296C{P["5V"][0]} 380 205 400 205 560C205 748 {B["5V"][0]} 748 {B["5V"][0]} {B["5V"][1]+4}', ORG)
    ctl = [('ENA', '~5', PUR), ('IN1', '7', GRN), ('IN2', '8', BLU), ('IN3', '~9', YEL), ('IN4', '~10', GRY), ('ENB', '~6', BRN)]
    for k, (a, b, col) in enumerate(ctl):
        x1, x2 = P[a][0], T[b][0]; cy = 380 + 10 * k
        v.wire(f'M{x1} 296C{x1} {cy} {x2} {cy+30} {x2} {T[b][1]}', col, 3.5)
    for k in ('GND', '~10', '~9', '8', '7', '~6', '~5'): v.ring(T[k])
    v.ring(B['5V'])
    v.num(640, 300, 1); v.num(270, 142, 2); v.num(630, 142, 3); v.num(398, 440, 4); v.num(205, 610, 5); v.num(470, 440, 6); v.num(282, 322, 7)
    v.lb(650, 318, '拔掉 ENA、ENB 跳線帽'); v.lb(282, 384, '開關', '#17212b', 'middle')
    v.lb(392, 470, 'GND 共地', '#17212b', 'end'); v.lb(196, 650, '5V 端子 → Uno 5V', '#17212b', 'end')
    v.lb(560, 470, '六條訊號線', '#17212b')
    return fig_frame(v.out(), '0 0 900 760', 'L298N 接兩顆 TT 馬達與 Arduino Uno 的擬真接線圖：電池正極經開關接 12V 端子，負極接 GND 端子；GND 端子另拉一條線到 Arduino 上排 GND（共地）；5V 端子接 Arduino 下排 5V；ENA、IN1、IN2、IN3、IN4、ENB 依序接 Arduino 的 ~5、7、8、~9、~10、~6；馬達 A 接 OUT1、OUT2，馬達 B 接 OUT3、OUT4。圓圈數字是接線步驟')

# ================= 圖 2：PCA9685 接兩顆舵機 =================
def battery_aa(v, x, y, label, sub):
    v.a(f'<rect x="{x}" y="{y}" width="200" height="96" rx="8" fill="#222428"/>')
    for k in range(4):
        xx = x + 10 + 47 * k
        v.a(f'<rect x="{xx}" y="{y+12}" width="40" height="72" rx="8" fill="#3e8f5a"/><text class="w" x="{xx+20}" y="{y+52}" text-anchor="middle">1.2V</text>')
    v.a(f'<text x="{x+100}" y="{y-24}" text-anchor="middle" style="font-weight:700">{label}</text><text class="s" x="{x+100}" y="{y-8}" text-anchor="middle">{sub}</text>')
    return (x + 70, y + 96), (x + 130, y + 96)

def fig2():
    v = V()
    T, B = uno(v, 40, 40)
    P = pca(v, 420, 330)
    bp, bm = battery_aa(v, 650, 70, '外接電源 5–6 V', '例：4 顆鎳氫 4.8 V，或 5 V 3 A 變壓器')
    v.wire(f'M{bp[0]} {bp[1]}C{bp[0]} 250 {P["TV+"][0]} 260 {P["TV+"][0]} {P["TV+"][1]}', RED)
    v.wire(f'M{bm[0]} {bm[1]}C{bm[0]} 260 {P["TGND"][0]} 270 {P["TGND"][0]} {P["TGND"][1]}', BLK)
    v.wire(f'M{T["GND"][0]} {T["GND"][1]-4}V24H560C596 24 600 60 600 160C600 300 380 {P["GND"][1]} {P["GND"][0]-4} {P["GND"][1]}', BLK, 3.5)
    v.wire(f'M{B["5V"][0]} {B["5V"][1]+4}C{B["5V"][0]} 340 360 {P["VCC"][1]} {P["VCC"][0]-4} {P["VCC"][1]}', ORG, 3.5)
    v.wire(f'M{B["A4"][0]} {B["A4"][1]+4}C{B["A4"][0]} 330 380 {P["SDA"][1]} {P["SDA"][0]-4} {P["SDA"][1]}', BLU, 3.5)
    v.wire(f'M{B["A5"][0]} {B["A5"][1]+4}C{B["A5"][0]} 320 396 {P["SCL"][1]} {P["SCL"][0]-4} {P["SCL"][1]}', YEL, 3.5)
    for pt in (T['GND'], B['5V'], B['A4'], B['A5']): v.ring(pt)
    # 舵機插在通道 0、1
    for k, (sx, lab) in enumerate(((440, '舵機 0'), (620, '舵機 1'))):
        cxp = P[(k, 'PWM')][0]
        v.a(f'<rect x="{cxp-6}" y="{P[(k,"PWM")][1]-6}" width="12" height="40" rx="2" fill="#2a2a2d" stroke="#555"/>')
        for j, col in enumerate((ORG, RED, '#6b4423')):
            v.a(f'<path class="lead" d="M{cxp-3+3*j} {P[(k,"GND")][1]+10}C{cxp-3+3*j} 540 {sx+40+10*j} 540 {sx+40+10*j} 570" stroke="{col}" style="stroke-width:2.4"/>')
        servo_small(v, sx, 570, lab)
    v.a('<text class="s" x="590" y="652" text-anchor="middle">舵機接頭插在排針上：橘線對 PWM（黃）、紅線對 V+、棕線對 GND</text>')
    v.num(560, 60, 1); v.num(300, 330, 2); v.num(430, 300, 3); v.num(760, 260, 4); v.num(410, 560, 5)
    v.lb(592, 312, 'GND → PCA9685 GND', '#17212b', 'end'); v.lb(296, 360, 'Uno 5V → VCC', ORG, 'end')
    v.lb(392, 274, 'A4 → SDA、A5 → SCL', '#17212b', 'end')
    v.lb(790, 300, '外接電源 → 綠色端子', '#17212b', 'end')
    v.a(f'<text x="{P["V+"][0]+34}" y="{P["V+"][1]+3}" style="fill:#ffd34d;font-weight:700;font-size:10px">不接</text><text x="{P["OE"][0]+34}" y="{P["OE"][1]+3}" style="fill:#ffd34d;font-weight:700;font-size:10px">不接</text>')
    return fig_frame(v.out(), '0 0 900 665', 'PCA9685 接兩顆舵機的擬真接線圖：Arduino 上排 GND 接 PCA9685 左側排針的 GND，下排 5V 接 VCC，A4 接 SDA，A5 接 SCL；外接 5–6 V 電源的正負極接綠色端子 V+ 與 GND；兩顆舵機插在通道 0、1 的排針上。圓圈數字是接線步驟')

# ================= 圖 3：PCA9685 發訊號給 L298N =================
def fig3():
    v = V()
    v.a('<text x="450" y="28" text-anchor="middle" style="font-weight:700">L298N 模組</text>')
    P = l298n(v, -10, -10)
    tt_motor(v, 'L', P, dy=-10, label='馬達 A'); tt_motor(v, 'R', P, dy=-10, label='馬達 B')
    bp, bm = battery18650(v, 30, 318, '電池 7.4 V', '只接 L298N')
    v.wire(f'M{bp[0]} {bp[1]}C300 {bp[1]} {P["12V"][0]} 320 {P["12V"][0]} {P["12V"][1]+10}', RED)
    v.wire(f'M{bm[0]} {bm[1]}C320 {bm[1]} {P["GND"][0]} 370 {P["GND"][0]} {P["GND"][1]+10}', BLK)
    Q = pca(v, 450, 470, chan_top=True)
    T, B = uno(v, 400, 690)
    ctl = [('ENA', PUR), ('IN1', GRN), ('IN2', BLU), ('IN3', YEL), ('IN4', GRY), ('ENB', BRN)]
    for k, (a, col) in enumerate(ctl):
        x1, y1 = P[a][0], P[a][1] + 10; x2, y2 = Q[(k, 'PWM')]
        v.wire(f'M{x1} {y1}C{x1} {380+8*k} {x2} {400+6*k} {x2} {y2}', col, 3.2)
    # I²C 與晶片電源：Uno 下排 → PCA9685 左側排針，從板子下方繞過去
    def route(pt, tgt, lane, col):
        v.wire(f'M{pt[0]} {pt[1]+4}V{lane[0]}H{lane[1]}V{tgt[1]}H{tgt[0]-4}', col, 3.2)
    route(B['A5'], Q['SCL'], (944, 366), '#c2185b')
    route(B['A4'], Q['SDA'], (936, 372), '#1aa3a3')
    route(B['GND'], Q['GND'], (928, 378), BLK)
    route(B['5V'], Q['VCC'], (920, 384), ORG)
    # GND：Uno 另一支 GND → L298N 的 GND 端子（和電池負極鎖在一起）
    v.wire(f'M{B["GND2"][0]} {B["GND2"][1]+4}V952H14V500C14 420 {P["GND"][0]-30} 400 {P["GND"][0]} {P["GND"][1]+10}', BLK, 3.2)
    for pt in (B['A4'], B['A5'], B['5V'], B['GND'], B['GND2']): v.ring(pt)
    v.lb(640, 400, '通道 0–5 的 PWM 腳 → ENA、IN1–IN4、ENB', '#17212b')
    v.lb(560, 972, 'Uno 下排 A4 → SDA、A5 → SCL、5V → VCC、GND → GND', '#17212b', 'middle')
    v.lb(24, 700, 'Uno 另一支 GND', '#17212b'); v.lb(24, 716, '→ L298N GND（共地）', '#17212b')
    v.a(f'<text x="{Q["V+"][0]+40}" y="{Q["V+"][1]+4}" style="fill:#ffffff;font-size:9px">（這裡不接舵機，V+ 不用接）</text>')
    return fig_frame(v.out(), '0 0 900 985', 'PCA9685 發訊號、L298N 出力的擬真接線圖：電池 7.4 V 接 L298N 的 12V 與 GND 端子，兩顆 TT 馬達接 OUT1 到 OUT4；PCA9685 通道 0 到 5 的 PWM 腳依序接 L298N 的 ENA、IN1、IN2、IN3、IN4、ENB；Arduino 下排的 A4、A5、5V、GND 接 PCA9685 左側排針的 SDA、SCL、VCC、GND；Arduino 另一支 GND 接 L298N 的 GND 端子，全部共地')

if __name__ == '__main__':
    p = sys.argv[1]
    s = open(p, encoding='utf-8', newline='').read()
    def replace_svg(key, new_svg):
        global s
        k = s.index(key)
        a = s.rindex('<svg', 0, k); e = s.index('</svg>', k) + 6
        s = s[:a] + new_svg + s[e:]

    replace_svg('aria-label="L298N 接兩顆 TT 馬達與 Arduino Uno 的實體接線圖', fig1())
    replace_svg('aria-label="PCA9685 接線圖：Arduino 以四條線連接控制排針', fig2())
    # 圖 3：連同圖例、說明一起換掉，並改成 .fig real
    k = s.index('aria-label="兩塊一起用的訊號流向')
    a = s.rindex('  <div class="fig">', 0, k)
    endmark = '</p>' + NL + '  </div>' + NL
    e = s.index(endmark, s.index('<p class="cap">', k)) + len(endmark)
    fig3html = ('  <div class="fig real">' + NL + '    ' + fig3() + NL +
                '    <div class="legend">' + NL +
                f'      <span><i style="background:{PUR}"></i><i style="background:{GRN}"></i><i style="background:{BLU}"></i><i style="background:{YEL}"></i><i style="background:{GRY}"></i><i style="background:{BRN}"></i>控制訊號：PCA9685 通道 0–5 → ENA、IN1、IN2、IN3、IN4、ENB</span>' + NL +
                '      <span><i style="background:#1aa3a3"></i>A4 → SDA</span><span><i style="background:#c2185b"></i>A5 → SCL</span>' + NL +
                f'      <span><i style="background:{ORG}"></i>Arduino 5V → VCC（晶片電源）</span><span><i style="background:{RED}"></i>大電流（電池 → L298N → 馬達）</span><span><i style="background:{BLK}"></i>GND（全部共地）</span>' + NL +
                '    </div>' + NL +
                '    <p class="cap"><b>怎麼看這張圖：</b>由下往上讀：Arduino 只用下排的四支腳（A4、A5、5V、GND）接到 PCA9685 左側的排針，透過 I²C 告訴它「幾號通道設成多少」。PCA9685 把命令變成通道 0–5 上的 6 條真正的訊號線，從上緣的黃色 PWM 腳接到 L298N 的控制排針。L298N 再依訊號把電池的大電流送給兩顆馬達。為了讓排針朝向 L298N，PCA9685 畫成轉了 180°，文字仍保持正向。Arduino 另一支 GND 接到 L298N 的 GND 端子，和電池負極鎖在一起，所有零件就共地了。</p>' + NL +
                '  </div>' + NL)
    s = s[:a] + fig3html + s[e:]
    if '.fig.real text.lb' not in s:
        o = '.fig.real .lead{'
        assert s.count(o) == 1
        s = s.replace(o, '.fig.real text.lb{font-size:11.5px;font-weight:700;stroke:#eef0f2;stroke-width:4;paint-order:stroke;stroke-linejoin:round}' + NL + o)
    open(p, 'w', encoding='utf-8', newline='').write(s)
    print('ok')
