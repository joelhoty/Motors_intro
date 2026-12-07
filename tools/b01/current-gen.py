# 產生 current-b01.html（樣式取自 tinkercad-b01.html）。用法：python tools/b01/current-gen.py tinkercad-b01.html current-b01.html，再 node tools/html2md.js current-b01.html
import sys, re
src, out = sys.argv[1], sys.argv[2]
base = open(src, encoding='utf-8').read().replace('\r\n', '\n')
css = base[base.index('<style>') + 7:base.index('</style>')]
css = css.replace('/* 版面：單欄講義，沿用 b01 系列的配色。先說模擬能練什麼，再依馬達種類給零件替換、接線圖與可直接貼上的程式，最後列出模擬不到的事。 */',
                  '/* 版面：單欄講義，沿用 b01 系列的配色。由電子與電流講起，再說 Arduino 的電流上限、直接接馬達的四個問題、電晶體開關、H 橋的電流路徑與正確接法。 */')
css += '''/* 電流路徑圖 */
.fig .wire{fill:none;stroke:var(--ink);stroke-width:1.6;stroke-linejoin:round}
.fig .pnl{fill:none;stroke:var(--line)}
.fig .sw{fill:var(--plot);stroke:var(--ink);stroke-width:1.4}
.fig .sw.on{fill:var(--good);stroke:var(--good)}
.fig .sw.bad{fill:var(--north);stroke:var(--north)}
.fig text.wt{fill:var(--panel);font-weight:700}
.fig .mtr{fill:var(--panel);stroke:var(--ink);stroke-width:1.6}
.fig .pc,.fig .pb,.fig .pg,.fig .pr,.fig .ps{fill:none;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}
.fig .pc{stroke:var(--copper)}.fig .ps{stroke:var(--south)}.fig .pr{stroke:var(--north)}
.fig .pg{stroke:var(--good);stroke-dasharray:7 5}
.fig .pb{stroke:var(--south);stroke-width:2.2;stroke-dasharray:5 4}
.fig .ax{fill:none;stroke:var(--muted);stroke-width:1}
.fig .dash{fill:none;stroke:var(--north);stroke-width:1.2;stroke-dasharray:5 4}
.fig .tr{fill:none;stroke-width:2.6;stroke-linejoin:round}
.fig .fill-ink{fill:var(--ink)}.fig .fill-c{fill:var(--copper)}.fig .fill-b{fill:var(--south)}.fig .fill-g{fill:var(--good)}.fig .fill-r{fill:var(--north)}
.fig text.cc{fill:var(--copper);font-weight:700}.fig text.cb{fill:var(--south);font-weight:700}.fig text.cg{fill:var(--good);font-weight:700}.fig text.cr{fill:var(--north);font-weight:700}
'''

defs = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
  <marker id="aC" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path class="fill-c" d="M0 0L10 5L0 10z"/></marker>
  <marker id="aB" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path class="fill-b" d="M0 0L10 5L0 10z"/></marker>
  <marker id="aG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path class="fill-g" d="M0 0L10 5L0 10z"/></marker>
  <marker id="aR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path class="fill-r" d="M0 0L10 5L0 10z"/></marker>
  <marker id="aS" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path class="fill-b" d="M0 0L10 5L0 10z"/></marker>
</defs></svg>
'''

def pts(p): return 'M' + 'L'.join(f'{x} {y}' for x, y in p)

# ---------- 圖 5：H 橋六種狀態 ----------
MK = {'pc': 'aC', 'pg': 'aG', 'pr': 'aR', 'ps': 'aS'}
def hb(ox, oy, title, motor, on, cls, segs, note, diodes=False):
    g = [f'<g transform="translate({ox},{oy})">',
         '<rect class="pnl" x="0" y="0" width="290" height="270" rx="6"/>',
         f'<text class="t" x="14" y="26">{title}</text>',
         '<path class="wire" d="M40 46H250M40 232H250M70 46V232M220 46V232M70 139H125M165 139H220"/>',
         '<text class="s" x="12" y="50">+V</text><text class="s" x="12" y="236">GND</text>']
    if diodes:
        g.append('<path class="wire" d="M40 232V155H70M220 122H250V46"/>'
                 '<path class="fill-ink" d="M32 196H48L40 182z"/><path class="wire" d="M32 182H48"/>'
                 '<path class="fill-ink" d="M242 96H258L250 82z"/><path class="wire" d="M242 82H258"/>'
                 '<text class="s" x="14" y="176">D3</text><text class="s" x="262" y="93">D2</text>')
    for s in segs:
        g.append(f'<path class="{cls}" d="{pts(s)}" marker-end="url(#{MK[cls]})"/>')
    for name, x, y in (('Q1', 50, 70), ('Q2', 200, 70), ('Q3', 50, 178), ('Q4', 200, 178)):
        st = ' on' if name in on else ''
        if name in on and cls == 'pr': st = ' bad'
        tc = ' class="wt"' if st else ''
        g.append(f'<rect class="sw{st}" x="{x}" y="{y}" width="40" height="30" rx="4"/><text{tc} x="{x+20}" y="{y+20}" text-anchor="middle">{name}</text>')
    g.append('<circle class="dot" cx="70" cy="139" r="3.5"/><circle class="dot" cx="220" cy="139" r="3.5"/>'
             '<circle class="mtr" cx="145" cy="139" r="20"/><text x="145" y="144" text-anchor="middle">M</text>'
             f'<text class="s" x="145" y="110" text-anchor="middle">{motor}</text>'
             f'<text class="s" x="145" y="258" text-anchor="middle">{note}</text></g>')
    return ''.join(g)

FWD = [[(70, 48), (70, 67)], [(70, 103), (70, 139), (122, 139)], [(168, 139), (220, 139), (220, 175)], [(220, 211), (220, 229)]]
REV = [[(220, 48), (220, 67)], [(220, 103), (220, 139), (168, 139)], [(122, 139), (70, 139), (70, 175)], [(70, 211), (70, 229)]]
BRK = [[(122, 139), (70, 139), (70, 175)], [(70, 211), (70, 232), (220, 232), (220, 213)], [(220, 175), (220, 139), (168, 139)]]
FWL = [[(40, 229), (40, 200)], [(40, 179), (40, 155), (70, 155), (70, 139), (122, 139)], [(168, 139), (220, 139), (220, 122), (250, 122), (250, 100)], [(250, 79), (250, 50)]]
SHT = [[(70, 48), (70, 67)], [(70, 103), (70, 175)], [(70, 211), (70, 229)]]
hbfig = ''.join([
    hb(10, 10, '正轉', '馬達：正轉', {'Q1', 'Q4'}, 'pc', FWD, 'Q1、Q4 導通：電流由左往右'),
    hb(310, 10, '反轉', '馬達：反轉', {'Q2', 'Q3'}, 'pc', REV, 'Q2、Q3 導通：電流由右往左'),
    hb(610, 10, '煞車（快停）', '馬達：發電、被拉停', {'Q3', 'Q4'}, 'ps', BRK, 'Q3、Q4 導通：電流在下半圈繞'),
    hb(10, 290, '滑行（自由停）', '馬達：靠慣性轉', set(), 'pc', [], '全部關閉：沒有電流路徑'),
    hb(310, 290, 'PWM 關閉的瞬間', '馬達：線圈電流還在流', set(), 'pg', FWL, '線圈電流經 D3、D2 流回電源', diodes=True),
    hb(610, 290, '直通短路（禁止）', '馬達：沒有電流', {'Q1', 'Q3'}, 'pr', SHT, 'Q1、Q3 同時導通：電源短路'),
])

# ---------- 圖 4：MOSFET 開關 ----------
def mos(ox, title, on):
    g = [f'<g transform="translate({ox},0)">',
         '<rect class="pnl" x="0" y="0" width="430" height="370" rx="6"/>',
         f'<text class="t" x="16" y="28">{title}</text>',
         '<text class="s" x="240" y="52" text-anchor="middle">+V（電池正極）</text>',
         '<path class="wire" d="M180 60H300M240 60V86M240 134V185M240 245V300M60 300H260M110 215H130M170 215H210M185 215V270M65 240V300"/>',
         # 220 Ω 與 10 kΩ 電阻
         '<path class="wire" d="M130 215l4-7 8 14 8-14 8 14 8-14 4 7"/><text class="s" x="150" y="200" text-anchor="middle">220 Ω</text>',
         '<path class="wire" d="M185 270l-7 4 14 8-14 8 7 4V300"/><text class="s" x="160" y="290" text-anchor="end">10 kΩ</text>',
         # 二極體
         '<path class="wire" d="M240 72H330V150H240"/><path class="fill-ink" d="M322 122H338L330 100z"/><path class="wire" d="M322 100H338"/>',
         '<text class="s" x="342" y="108">飛輪</text><text class="s" x="342" y="124">二極體</text>',
         '<text class="s" x="240" y="322" text-anchor="middle">GND（電池負極，也接 Arduino GND）</text>']
    if on:
        g.append('<path class="pc" d="M232 62V84" marker-end="url(#aC)"/><path class="pc" d="M232 136V183" marker-end="url(#aC)"/><path class="pc" d="M232 247V296" marker-end="url(#aC)"/>'
                 '<path class="pb" d="M112 228H206" marker-end="url(#aB)"/>'
                 '<text class="cc" x="16" y="70">大電流迴路</text><text class="s" x="16" y="88">電池 → 馬達 → MOSFET → GND</text><text class="s" x="16" y="104">數百 mA 到數 A</text>'
                 '<text class="cb" x="16" y="270">控制訊號</text><text class="s" x="16" y="352">閘極電流幾乎是 0，Arduino 只負責下命令</text>')
    else:
        g.append('<path class="pg" d="M240 136V150H330V125" marker-end="url(#aG)"/><path class="pg" d="M330 97V72H240V84" marker-end="url(#aG)"/>'
                 '<text class="cg" x="16" y="70">續流迴路</text><text class="s" x="16" y="88">馬達 → 二極體 → 馬達</text><text class="s" x="16" y="104">電流慢慢變小，不會有尖峰</text>'
                 '<text class="s" x="16" y="352">MOSFET 已關閉，大電流迴路斷開</text>')
    sw = 'sw on' if on else 'sw'
    tc = ' class="wt"' if on else ''
    g.append(f'<circle class="mtr" cx="240" cy="110" r="24"/><text x="240" y="115" text-anchor="middle">M</text>'
             f'<rect class="{sw}" x="210" y="185" width="60" height="60" rx="4"/><text{tc} x="240" y="212" text-anchor="middle">MOSFET</text><text{tc} x="240" y="230" text-anchor="middle">{"導通" if on else "關閉"}</text>'
             '<text class="s" x="252" y="180">D</text><text class="s" x="252" y="262">S</text><text class="s" x="200" y="210" text-anchor="end">G</text>'
             '<rect class="box" x="20" y="190" width="90" height="50" rx="4"/><text x="65" y="212" text-anchor="middle">Arduino</text><text class="p" x="65" y="230" text-anchor="middle">D9</text>'
             '<circle class="dot" cx="185" cy="215" r="3"/><circle class="dot" cx="240" cy="72" r="3"/><circle class="dot" cx="240" cy="150" r="3"/></g>')
    return ''.join(g)
mosfig = mos(10, 'MOSFET 導通：馬達轉', True) + mos(460, 'MOSFET 關閉的瞬間', False)

page = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="claude:viewport-fit-sides" content="cover">
<title>電流與驅動原理：為什麼馬達不能直接接 Arduino</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&family=JetBrains+Mono:wght@400;600&display=swap">
<style>{css}</style>
</head>
<body>
{defs}<div class="wrap">
<header>
  <nav class="crumb" aria-label="位置"><a href="index.html">← 回教材索引</a></nav>
  <div class="eyebrow">馬達的類型與驅動 · 電流與驅動原理 · b01 版</div>
  <h1>電流從哪裡來：為什麼馬達不能直接接 Arduino</h1>
  <p class="lead">「馬達一定要接驅動板」這句話每份講義都提過。這一頁把原因講清楚：電流是什麼、Arduino 能給多少電流、大電流馬達直接接上會遇到哪四種問題，以及電晶體與 H 橋怎麼做到「小電流指揮大電流」。</p>
  <p>怎麼讀這一頁：沒學過電學的話，從<a href="#electron">電子與電流</a>讀起；已經懂歐姆定律，可以直接跳到<a href="#direct">直接接上會怎樣</a>。H 橋的電流怎麼走，在<a href="#hbridge">H 橋</a>一節。</p>
  <nav aria-label="章節">
    <a href="#electron">電子與電流</a><a href="#loop">迴路與共地</a><a href="#limits">Arduino 能給多少</a><a href="#direct">直接接上會怎樣</a><a href="#switch">電晶體開關</a><a href="#hbridge">H 橋</a><a href="#wiring">正確接法</a><a href="#estimate">估算電流</a><a href="#myth">常見誤會</a><a href="#terms">名詞</a>
  </nav>
</header>

<section id="electron">
  <h2>電子與電流：誰在動、往哪裡動</h2>
  <p class="intro"><b>這一節回答</b>：電線裡流動的到底是什麼？為什麼電路圖上的箭頭，和電子移動的方向剛好相反？</p>
  <p class="key">電流是電荷的流動。金屬導線裡真正在移動的是<b>電子</b>，方向是從電源負極往正極；但電路圖和講義用的是<b>慣例電流</b>，方向規定為從正極流向負極。兩者描述同一件事，只是方向相反。</p>
  <div class="prose">
    <p>銅這類金屬，每個原子都有一些外層電子可以在原子之間自由移動。接上電池後，電池在導線兩端造成<span class="term">電壓</span>，像是一股推力，自由電子就被推著，整體往電池正極的方向漂移。</p>
    <p>為什麼有兩種方向？18 世紀的科學家先規定電流「從正極流到負極」，一百多年後才發現金屬裡移動的其實是帶負電的電子。這個規定已經用在所有公式和電路圖上，所以就沿用下來。只要整張圖用同一種方向，算出來的答案都一樣。<b>本頁圖上的箭頭都是慣例電流。</b></p>
    <p>電流的單位是安培（A）。1 A 表示每秒約有 6.24×10¹⁸ 個電子通過導線的某個截面；1 mA（毫安）是千分之一安培。</p>
    <p>電子其實走得很慢：1 A 的電流在截面積 1 mm² 的銅線裡，電子平均每秒只前進約 0.07 mm。開關一按燈就亮，是因為整條線裡本來就充滿電子，電壓一加上去，整條線上的電子<b>同時</b>開始移動。就像一條裝滿水的水管，一端推進一點水，另一端馬上有水出來。</p>
  </div>
  <div class="fig"><svg viewBox="0 0 900 300" role="img" aria-label="電子與慣例電流方向對照圖：電池與馬達接成一圈。外側橘色箭頭是慣例電流，從電池正極出發，順時針經過馬達回到負極；內側藍色的電子方向相反，從負極出發逆時針移動">
    <path class="wire" d="M200 130V70H700V122M700 178V230H200V170"/>
    <path class="wire" d="M170 135H230M185 165H215"/><path class="wire" d="M200 135V130M200 165V170"/>
    <text x="242" y="139">+</text><text x="242" y="172">−</text><text x="160" y="155" text-anchor="end">電池</text>
    <circle class="mtr" cx="700" cy="150" r="28"/><text x="700" y="155" text-anchor="middle">M</text><text x="740" y="155">馬達</text>
    <path class="pc" d="M330 52H570" marker-end="url(#aC)"/><path class="pc" d="M718 95V118" marker-end="url(#aC)"/><path class="pc" d="M570 248H330" marker-end="url(#aC)"/><path class="pc" d="M182 110V75" marker-end="url(#aC)"/>
    <text class="cc" x="450" y="38" text-anchor="middle">電流（慣例方向）：正極 → 馬達 → 負極</text>
    <g class="fill-b"><circle cx="300" cy="70" r="4"/><circle cx="360" cy="70" r="4"/><circle cx="420" cy="70" r="4"/><circle cx="480" cy="70" r="4"/><circle cx="540" cy="70" r="4"/><circle cx="600" cy="70" r="4"/><circle cx="300" cy="230" r="4"/><circle cx="360" cy="230" r="4"/><circle cx="420" cy="230" r="4"/><circle cx="480" cy="230" r="4"/><circle cx="540" cy="230" r="4"/><circle cx="600" cy="230" r="4"/></g>
    <path class="pb" d="M570 90H330" marker-end="url(#aB)"/><path class="pb" d="M330 212H570" marker-end="url(#aB)"/>
    <text class="cb" x="450" y="120" text-anchor="middle">電子：負極 → 馬達 → 正極（方向相反）</text>
    <text class="s" x="450" y="190" text-anchor="middle">藍點是導線裡的自由電子</text>
  </svg>
  <p class="cap"><b>怎麼看這張圖</b>：外側的橘色箭頭是慣例電流，從電池正極出發，順時針繞一圈回到負極；內側的藍色箭頭是電子實際移動的方向，剛好相反。之後的圖只畫橘色的慣例電流。</p></div>
  <div class="prose"><p>接下來會用到四個量，先用水管來想：</p></div>
  <div class="tbl"><table>
    <thead><tr><th>量</th><th>單位</th><th>水管比喻</th><th>和馬達的關係</th></tr></thead>
    <tbody>
      <tr><th scope="row">電壓 V</th><td>伏特（V）</td><td>水壓，兩處的水位差</td><td>電壓越高，馬達轉越快</td></tr>
      <tr><th scope="row">電流 I</th><td>安培（A）</td><td>每秒流過的水量</td><td>電流越大，馬達出力（轉矩）越大</td></tr>
      <tr><th scope="row">電阻 R</th><td>歐姆（Ω）</td><td>水管變窄的地方，阻擋水流</td><td>線圈電阻越小，啟動電流越大</td></tr>
      <tr><th scope="row">功率 P</th><td>瓦特（W）</td><td>水流每秒做的功</td><td>P = V × I；電阻上的功率都變成熱</td></tr>
    </tbody></table></div>
  <div class="prose">
    <p>兩條式子貫穿整頁：<b>歐姆定律 I = V ÷ R</b>，電壓固定時，電阻越小電流越大；<b>電阻發熱 P = I² × R</b>，電流加倍，熱變成四倍。後面「腳位燒掉」「L298N 很燙」都是第二條式子的結果。</p>
  </div>
  <div class="recap"><p><b>重點回顧</b></p><ul>
    <li>金屬導線裡移動的是電子，方向從負極到正極；電路圖用的慣例電流方向相反，從正極到負極。</li>
    <li>電子走得很慢，但整條線同時被推動，所以開關一按就有反應。</li>
    <li>I = V ÷ R；電阻上的熱是 I² × R，電流加倍、熱變四倍。</li>
  </ul></div>
</section>

<section id="loop">
  <h2>電流一定要走一整圈：迴路與共地</h2>
  <p class="intro"><b>這一節回答</b>：為什麼電流一定要有「回去的路」？為什麼馬達電源的 GND 要和 Arduino 的 GND 接在一起？</p>
  <p class="key">電流只能在封閉的<b>迴路</b>裡流：從電源正極出發，經過負載，回到<b>同一個電源</b>的負極。迴路上任何一處斷開，整圈電流都會停；迴路上的每一段，流過的電流都一樣大。</p>
  <div class="prose">
    <p>所以談「馬達要多少電流」，要檢查的是整圈路上的每一個零件：電池、導線、接頭、驅動板，因為它們流的是同一個電流。哪一處撐不住，哪一處就先發熱、先燒。</p>
    <p>電壓永遠是<b>兩點之間</b>的差。Arduino 的腳位輸出 5 V，意思是「比 Arduino 自己的 GND 高 5 V」。驅動板要看懂這個訊號，必須拿同一個 GND 當比較的零點，這就是<span class="term">共地</span>。沒有共地，訊號電流沒有回去的路，驅動板量到的電壓不確定，馬達會不轉或亂轉。</p>
    <p>共地只把兩個電源的<b>負極</b>接在一起，讓兩邊用同一個零點。正極絕對不能接在一起：7.4 V 的電池和 USB 的 5 V 接在一起，電流會從電壓高的一邊大量灌進另一邊。</p>
    <p>共地也有要注意的地方：如果馬達的大電流和 Arduino 共用一段細的 GND 線，這段線本身的電阻會產生壓降，Arduino 的「零點」就會隨著馬達電流上下跳動，稱為<span class="term">地彈</span>。所以大電流要直接流回電池，不要繞經 Arduino，做法見<a href="#wiring">正確接法</a>。</p>
  </div>
  <div class="recap"><p><b>重點回顧</b></p><ul>
    <li>電流一定要走完一整圈，迴路上每一段的電流都一樣大。</li>
    <li>共地是把負極接在一起，讓訊號有共同的零點；正極不能接在一起。</li>
    <li>大電流的回程直接回電池，不要經過 Arduino 的 GND。</li>
  </ul></div>
</section>

<section id="limits">
  <h2>Arduino 能給多少電流</h2>
  <p class="intro"><b>這一節回答</b>：Arduino 的 I/O 腳位與電源腳位，各自能安全地輸出多少電流？這些數字從哪裡來？</p>
  <p class="key">一支 I/O 腳位建議 20 mA 以內，<b>絕對上限 40 mA</b>；整顆晶片所有腳位加起來不能超過 200 mA；用 USB 供電時，整塊板子最多約 500 mA。一顆小馬達啟動時要的電流，輕易就超過其中任何一個。</p>
  <div class="tbl"><table>
    <thead><tr><th>項目</th><th>上限</th><th>超過會怎樣</th><th>數字的來源</th></tr></thead>
    <tbody>
      <tr><th scope="row">I/O 腳位（建議）</th><td>20 mA</td><td>輸出電壓明顯下降，HIGH 不再接近 5 V</td><td>ATmega328P 規格書的測試條件</td></tr>
      <tr><th scope="row">I/O 腳位（絕對上限）</th><td>40 mA</td><td>腳位內部的電晶體過熱，可能永久損壞</td><td>規格書的絕對最大額定值</td></tr>
      <tr><th scope="row">晶片 VCC／GND 總電流</th><td>200 mA</td><td>晶片內部的電源線路過熱，整顆晶片損壞</td><td>規格書的絕對最大額定值</td></tr>
      <tr><th scope="row">USB 供電，整塊板子</th><td>約 500 mA</td><td>板上的自恢復保險絲斷開，或電腦關閉該 USB 埠</td><td>Uno R3 線路圖上的 500 mA 保險絲</td></tr>
      <tr><th scope="row">5V 腳位（DC 插座供電）</th><td>依輸入電壓而定</td><td>板上穩壓器過熱，輸出下降或自動關閉</td><td>輸入 9 V、輸出 0.5 A 時，穩壓器要散掉 (9 − 5) × 0.5 = 2 W，已經很燙</td></tr>
      <tr><th scope="row">3.3V 腳位</th><td>約 150 mA</td><td>3.3 V 穩壓器過載</td><td>Uno R3 的 3.3 V 穩壓器規格</td></tr>
    </tbody></table></div>
  <div class="prose">
    <p>數值以 Arduino Uno R3（ATmega328P）為準。ESP32、Raspberry Pi Pico 等其他開發板大多是 3.3 V 邏輯，腳位與電源的上限都不一樣，用之前要查各自的規格書；它們一樣不能直接推馬達。</p>
    <p>為什麼腳位只能給這麼少？每支 I/O 腳位裡面是兩個小電晶體：一個把腳位接到 5 V（輸出 HIGH），一個把腳位接到 GND（輸出 LOW）。晶片上有二十幾支腳，每支只需要點亮 LED 或送訊號給別的晶片，所以這些電晶體做得很小。小電晶體導通時本身就有電阻，約 25 Ω（由規格書的電壓—電流曲線估算的典型值）。電流越大，它自己分到的電壓和發熱就越多。</p>
  </div>
  <div class="recap"><p><b>重點回顧</b></p><ul>
    <li>I/O 腳位：建議 20 mA，絕對上限 40 mA。晶片總和 200 mA。USB 整塊板子約 500 mA。</li>
    <li>腳位裡面是小電晶體，本身約 25 Ω，是設計來送訊號的，不是用來供電的。</li>
  </ul></div>
</section>

<section id="direct">
  <h2>大電流馬達直接接上 Arduino，會發生什麼</h2>
  <p class="intro"><b>這一節回答</b>：把馬達直接接在 I/O 腳位或 5V 腳位，會遇到哪些問題？每個問題背後的原理是什麼？</p>
  <p class="key">會同時遇到四個問題：<b>腳位推不動也撐不住</b>、<b>斷電瞬間的電壓尖峰</b>、<b>電源被拖垮讓 Arduino 重開機</b>、<b>電刷火花造成雜訊</b>。前兩個會弄壞腳位或晶片；後兩個讓程式行為怪異，而且很難查出原因。</p>
  <div class="tbl"><table>
    <thead><tr><th>問題</th><th>什麼時候發生</th><th>後果</th><th>背後的原理</th></tr></thead>
    <tbody>
      <tr><th scope="row">1　腳位推不動</th><td>馬達接在 I/O 腳位</td><td>馬達不轉或只抖一下；腳位過熱損壞</td><td>歐姆定律、P = I² × R</td></tr>
      <tr><th scope="row">2　電壓尖峰</th><td>切斷馬達電流的瞬間</td><td>擊穿腳位或電晶體</td><td>電感：V = L × di/dt</td></tr>
      <tr><th scope="row">3　電源被拖垮</th><td>馬達接在 5V 腳位</td><td>Arduino 反覆重開機、USB 斷線</td><td>啟動電流 = V ÷ R、電源內阻</td></tr>
      <tr><th scope="row">4　雜訊干擾</th><td>馬達運轉時</td><td>序列埠亂碼、感測器讀值亂跳</td><td>電刷火花、電流快速變化</td></tr>
    </tbody></table></div>

  <h3>問題 1：腳位推不動，自己先燒</h3>
  <div class="prose"><p>實際算一次。假設一顆小馬達的線圈電阻是 5 Ω（假設值，你的馬達可以用電表量），直接接在 I/O 腳位和 GND 之間，腳位輸出 HIGH：</p></div>
  <pre class="code">電路：5 V → 腳位內部 約 25 Ω → 馬達 5 Ω → GND

總電阻          = 25 + 5        = 30 Ω
電流            = 5 ÷ 30        ≈ 0.17 A = 170 mA   （絕對上限 40 mA 的 4 倍）
馬達分到的電壓  = 0.17 × 5      ≈ 0.8 V             （不夠讓馬達啟動）
腳位分到的電壓  = 0.17 × 25     ≈ 4.2 V
腳位內部發熱    = 0.17² × 25    ≈ 0.7 W             （正常使用時約 0.01 W）</pre>
  <div class="fig"><svg viewBox="0 0 900 310" role="img" aria-label="馬達直接接在 I/O 腳位的電路與電壓分配圖：5 V 經過晶片內部約 25 Ω 的電晶體、腳位 D9、5 Ω 的馬達到 GND。下方長條顯示 5 V 中有 4.2 V 落在腳位內部變成熱，馬達只分到 0.8 V">
    <rect class="pnl" x="30" y="40" width="370" height="130" rx="6" style="stroke-dasharray:6 4;stroke:var(--muted)"/>
    <text class="s" x="44" y="62">ATmega328P 晶片內部</text>
    <path class="wire" d="M90 110H180M300 110H400M400 110H520M580 110H760V132"/>
    <path class="wire" d="M180 110l5-10 10 20 10-20 10 20 10-20 10 20 10-20 10 20 10-20 10 20 10-20 5 10"/>
    <circle class="dot" cx="90" cy="110" r="4"/><text x="80" y="115" text-anchor="end">5 V</text>
    <text class="s" x="240" y="90" text-anchor="middle">腳位內部的電晶體，約 25 Ω</text>
    <rect class="chip" x="392" y="102" width="16" height="16"/><text class="p" x="412" y="136">D9</text>
    <circle class="mtr" cx="550" cy="110" r="28"/><text x="550" y="115" text-anchor="middle">M</text><text class="s" x="550" y="158" text-anchor="middle">馬達 約 5 Ω</text>
    <path class="wire" d="M744 132H776M750 139H770M756 146H764"/><text class="s" x="760" y="166" text-anchor="middle">GND</text>
    <path class="pr" d="M430 88H500" marker-end="url(#aR)"/><text class="cr" x="465" y="76" text-anchor="middle">約 170 mA</text><text class="s" x="465" y="58" text-anchor="middle">（上限只有 40 mA）</text>
    <text x="100" y="208">5 V 怎麼分配？電流處處相同，電阻大的一段分到的電壓多</text>
    <rect class="fill-r" x="100" y="220" width="588" height="34"/><rect class="fill-g" x="688" y="220" width="112" height="34"/>
    <text class="wt" x="394" y="242" text-anchor="middle">腳位內部 4.2 V</text><text class="wt" x="744" y="242" text-anchor="middle">0.8 V</text>
    <text class="s" x="394" y="278" text-anchor="middle">變成晶片裡約 0.7 W 的熱</text><text class="s" x="744" y="278" text-anchor="middle">馬達拿到的，轉不起來</text>
  </svg>
  <p class="cap"><b>怎麼看這張圖</b>：上半是電路，電流從 5 V 經過晶片內部的電晶體、腳位、馬達，流到 GND。下半的長條是 5 V 的分配：電晶體的電阻比馬達大，分走大部分的電壓，馬達只剩不到 1 V。</p></div>
  <div class="prose">
    <p>結果是：馬達只拿到不到 1 V，轉不起來或只抖一下；大部分的能量在腳位內部變成熱。這個電流是絕對上限的 4 倍，腳位內部的電晶體可能很快就損壞。常見的症狀是那支腳位從此輸出不了 HIGH，嚴重時整顆晶片發燙、無法上傳程式。</p>
    <p>這裡的關鍵是：<b>電流不是 Arduino 決定要給多少，而是由整個迴路的電阻決定</b>。負載的電阻越小，迴路就會流越多電流；腳位擋不住，只能自己承受。</p>
    <p>那如果是很小的馬達，例如手機的震動馬達，電流在 40 mA 以內呢？還是有下面問題 2 的電壓尖峰，所以仍然建議透過電晶體並加上二極體，不要直接接。</p>
  </div>

  <h3>問題 2：斷電瞬間的電壓尖峰</h3>
  <div class="prose">
    <p>馬達的線圈是一個<span class="term">電感</span>。電感的特性是<b>電流不肯突然改變</b>：電流正在流的時候，如果想把它瞬間切斷，線圈會自己產生電壓，試圖讓電流繼續流。產生的電壓是 V = L × di/dt，電流變化得越快，電壓越高。</p>
  </div>
  <pre class="code">線圈電感 L = 1 mH（小馬達的估算值）
電流 0.5 A 在 1 µs 內被切斷

V = L × di/dt = 0.001 × 0.5 ÷ 0.000001 = 500 V</pre>
  <div class="prose">
    <p>電壓實際上到不了 500 V，因為在那之前，電路裡最弱的地方就會被擊穿：產生火花，或讓電晶體崩潰導通，電流就從那裡找到出路。如果最弱的地方是 Arduino 的腳位或驅動電晶體，被犧牲的就是它。可以想成水錘：水管裡的水正在快速流，突然把閥門關死，水的慣性會在閥門處撞出很高的壓力。</p>
    <p>解法是給電流一條安全的出路：在馬達兩端<b>反向</b>並聯一顆二極體，稱為<span class="term">飛輪二極體</span>（也叫續流二極體）。平常它不導通；斷電的瞬間，線圈電流改從二極體繞回線圈自己，在電阻上慢慢消耗掉，電壓最多只比電源高約 0.7 V。L298N 模組上那 8 顆二極體、MOSFET 內建的本體二極體，做的都是這件事。</p>
  </div>

  <h3>問題 3：電源被拖垮，Arduino 重開機</h3>
  <div class="prose">
    <p>如果改把馬達接在 5V 腳位，不經過 I/O 腳位，還是會出問題。馬達剛啟動、還沒轉起來的時候，沒有<a href="dc-motor-b01.html#dynamics">反電動勢</a>擋著，電流只受線圈電阻限制：<b>啟動電流 = V ÷ R</b>。5 V ÷ 5 Ω = 1 A，是 USB 能給的兩倍。</p>
    <p>任何電源都有<span class="term">內阻</span>：USB 線、接頭、電腦的 USB 埠都有電阻。大電流流過內阻，電壓就往下掉。5V 腳位的電壓掉到約 2.7 V 以下時，ATmega328P 的<span class="term">低電壓偵測</span>（Brown-out Detection）會讓晶片重開機，避免它在電壓不足時亂執行指令。</p>
    <p>結果就是：馬達一啟動，Arduino 重開機；重開機時腳位歸零，馬達停下、電壓回升；程式從 <code>setup()</code> 重新開始，又啟動馬達，又重開機……看起來像程式陷入無限迴圈。電流再大一些，Uno 板上 500 mA 的自恢復保險絲會斷開，或電腦偵測到 USB 過流，直接關掉那個埠。</p>
  </div>
  <div class="fig"><svg viewBox="0 0 900 320" role="img" aria-label="示意波形圖。左：馬達接在 5V 腳位時，馬達一啟動電壓就掉到 2.7 V 以下，Arduino 重開機，電壓回升後程式又啟動馬達，反覆循環。右：開關切斷馬達電流的瞬間，沒有二極體時電壓衝到很高，有飛輪二極體時只比電源高一點">
    <text class="t" x="60" y="30">5V 腳位的電壓（馬達接在 5V 腳位）</text>
    <path class="ax" d="M60 50V260H420"/><text class="s" x="52" y="84" text-anchor="end">5 V</text><text class="s" x="52" y="264" text-anchor="end">0 V</text><text class="s" x="420" y="280" text-anchor="end">時間 →</text>
    <path class="dash" d="M60 163H420"/><text class="cr" x="60" y="300" style="font-size:11.5px">紅色虛線 2.7 V：電壓低於這條線，晶片就重開機</text>
    <path class="tr" style="stroke:var(--copper)" d="M60 80H150L160 190H185L195 80H290L300 190H325L335 80H420"/>
    <text class="s" x="150" y="72" text-anchor="middle">馬達啟動</text><text class="s" x="172" y="212" text-anchor="middle">重開機</text><text class="s" x="312" y="212" text-anchor="middle">又重開機</text>
    <text class="s" x="242" y="72" text-anchor="middle">程式重新開始</text>
    <text class="t" x="500" y="30">切斷電流的瞬間，開關上的電壓</text>
    <path class="ax" d="M500 50V260H860"/><text class="s" x="492" y="164" text-anchor="end">5 V</text><text class="s" x="492" y="264" text-anchor="end">0 V</text><text class="s" x="860" y="280" text-anchor="end">時間 →</text>
    <path class="ax" d="M640 50V260" style="stroke-dasharray:4 4"/><text class="s" x="646" y="276">開關斷開</text>
    <path class="tr" style="stroke:var(--north)" d="M500 258H640L644 52M652 52L668 150L690 160H860"/>
    <path class="tr" style="stroke:var(--good)" d="M500 260H640L646 146L700 160H860"/>
    <text class="cr" x="660" y="70">沒有二極體：衝到數十～數百伏</text><text class="cg" x="710" y="140">有飛輪二極體：只高一點</text>
    <text class="s" x="570" y="250" text-anchor="middle">開關導通中</text>
  </svg>
  <p class="cap"><b>怎麼看這張圖</b>：兩張都是示意，不是實測波形。左圖的橘線是 Arduino 的電源電壓，每次馬達啟動就掉到紅色虛線以下，晶片重開機。右圖是開關斷開那一刻：紅線沒有二極體，電壓衝出圖外；綠線有飛輪二極體，電壓只比電源高約 0.7 V。</p></div>
  <div class="prose"><p>「舵機一動，Arduino 就重開機」也是同一個原因，見<a href="mg996r-servo-b01.html#power">MG996R 的供電</a>。</p></div>

  <h3>問題 4：雜訊干擾</h3>
  <div class="prose">
    <p>有刷馬達的碳刷和換向器每轉一圈都會接觸、分開好幾次。每次分開都是一次小小的斷電，產生火花和電壓尖峰，也就是問題 2 的縮小版。再加上 PWM 讓電流每秒開關幾百到幾萬次，這些快速變化會沿著電源線和 GND 傳回 Arduino，馬達的導線也會像天線一樣向外發射雜訊。</p>
    <p>常見症狀：序列埠出現亂碼、<code>analogRead()</code> 讀值亂跳、感測器偶爾誤判，嚴重時程式當掉。解法：在馬達的兩個端子之間焊一顆 0.1 µF 陶瓷電容，吸收火花的高頻雜訊；驅動板的電源輸入端並一顆 100 µF 以上的電解電容，補上啟動瞬間的大電流；馬達的兩條線絞在一起，縮小迴路面積。</p>
  </div>
  <div class="recap"><p><b>重點回顧</b></p><ul>
    <li>接在 I/O 腳位：電流由迴路電阻決定，遠超 40 mA，電壓大多落在腳位內部，馬達轉不動、腳位燒掉。</li>
    <li>切斷電流的瞬間，線圈會產生很高的電壓；飛輪二極體給電流一條出路。</li>
    <li>接在 5V 腳位：啟動電流 V ÷ R 把電壓拉低，觸發低電壓偵測，Arduino 反覆重開機。</li>
    <li>電刷火花與 PWM 會產生雜訊，用電容和絞線降低。</li>
  </ul></div>
</section>

<section id="switch">
  <h2>解法：讓小電流去控制大電流</h2>
  <p class="intro"><b>這一節回答</b>：腳位給不了大電流，那要怎麼用它控制馬達？電晶體在電路裡做什麼？</p>
  <p class="key">電晶體是一個<b>用電控制的開關</b>：控制端只要很小的電流（MOSFET 幾乎是 0），就能讓另外兩端之間通過大電流。Arduino 只管控制端；馬達的大電流走另一個迴路，由電池直接供應，<b>不經過 Arduino</b>。</p>
  <div class="fig"><svg viewBox="0 0 900 380" role="img" aria-label="用 MOSFET 控制馬達的電路，兩格對照。左格 MOSFET 導通：橘色大電流從電池正極經過馬達、MOSFET 流回 GND，藍色虛線是 Arduino 送到閘極的控制訊號。右格 MOSFET 關閉的瞬間：綠色續流電流從馬達經飛輪二極體繞回馬達">{mosfig}</svg>
  <p class="cap"><b>怎麼看這張圖</b>：兩格是同一個電路。左格導通時，橘色的大電流只在「電池 → 馬達 → MOSFET → GND」這一圈流，Arduino 只送出藍色的控制訊號。右格是 MOSFET 剛關閉的瞬間，線圈電流改走綠色的路，經飛輪二極體繞回馬達。</p></div>
  <div class="prose">
    <ul>
      <li><b>控制迴路</b>：Arduino 腳位 → 220 Ω → MOSFET 的閘極（G）。閘極像一個小電容，只在切換的瞬間有一點充放電電流，平常幾乎是 0。220 Ω 用來限制這個瞬間電流；10 kΩ 把閘極拉到 GND，讓 Arduino 還沒開機時 MOSFET 保持關閉。</li>
      <li><b>大電流迴路</b>：電池正極 → 馬達 → 汲極（D）→ 源極（S）→ 電池負極。這一圈可以是好幾安培，完全不經過 Arduino。</li>
      <li><b>關閉的瞬間</b>：線圈電流經過飛輪二極體繞回馬達，不會產生尖峰。</li>
    </ul>
    <p>要選<span class="term">邏輯準位 MOSFET</span>（例如 IRLZ44N），閘極只要 5 V 就能完全導通。一般的 MOSFET 要 10 V 左右才完全導通，用 5 V 驅動時只導通一半，本身電阻大，會發燙。</p>
    <p>這個電路可以接 PWM 調速，但只能讓馬達往一個方向轉。要能正反轉，就需要下一節的 H 橋。</p>
  </div>
  <div class="recap"><p><b>重點回顧</b></p><ul>
    <li>電晶體讓小的控制訊號去開關大電流；大電流迴路不經過 Arduino。</li>
    <li>MOSFET 閘極幾乎不吃電流；用 5 V 驅動要選邏輯準位的型號。</li>
    <li>馬達兩端一定要有飛輪二極體。</li>
  </ul></div>
</section>

<section id="hbridge">
  <h2>H 橋：讓電流可以從兩個方向流過馬達</h2>
  <p class="intro"><b>這一節回答</b>：H 橋的四個開關怎麼組合，讓馬達正轉、反轉、煞車、滑行？PWM 關閉的那一小段時間，馬達的電流跑去哪裡？哪一種組合絕對不能出現？</p>
  <p class="key">有刷馬達的轉向，由<b>電流從哪一端流進馬達</b>決定。H 橋用四個開關，把馬達的兩端分別接到電源正極或 GND：左上和右下導通，電流由左往右；右上和左下導通，電流由右往左。<b>同一側的上下兩個開關絕對不能同時導通</b>，否則電源會直接短路。</p>
  <div class="prose">
    <p>四個開關排成英文字母 H：左右兩根直柱各是一組「上開關＋下開關」，中間那一橫是馬達。本節把它們叫做 Q1（左上）、Q2（右上）、Q3（左下）、Q4（右下）。實際的開關是電晶體：L298N 用雙極性電晶體，TB6612FNG 等較新的晶片用 MOSFET。</p>
  </div>
  <div class="fig"><svg viewBox="0 0 900 570" role="img" aria-label="H 橋六種狀態的電流路徑圖。正轉：Q1、Q4 導通，電流由左往右流過馬達。反轉：Q2、Q3 導通，電流由右往左。煞車：Q3、Q4 導通，馬達發電產生的電流在下半圈繞。滑行：四個開關全部關閉，沒有電流路徑。PWM 關閉的瞬間：線圈電流經二極體 D3、D2 流回電源。直通短路：Q1、Q3 同時導通，電源直接短路到 GND，禁止">{hbfig}</svg>
  <p class="cap"><b>怎麼看這張圖</b>：每一格是同一個 H 橋，綠色方塊是導通的開關，粗線是電流走的路。橘色是電源送出的電流，藍色是煞車時馬達自己發出的電流，綠色虛線是 PWM 關閉時線圈的續流，紅色是禁止的直通短路。</p></div>
  <div class="tbl"><table>
    <thead><tr><th>狀態</th><th>導通的開關</th><th>馬達兩端</th><th>電流路徑</th><th>結果</th></tr></thead>
    <tbody>
      <tr><th scope="row">正轉</th><td>Q1、Q4</td><td>左接 +V，右接 GND</td><td>+V → Q1 → 馬達（左→右）→ Q4 → GND</td><td>正轉</td></tr>
      <tr><th scope="row">反轉</th><td>Q2、Q3</td><td>左接 GND，右接 +V</td><td>+V → Q2 → 馬達（右→左）→ Q3 → GND</td><td>反轉</td></tr>
      <tr><th scope="row">煞車（快停）</th><td>Q3、Q4</td><td>兩端都接 GND</td><td>馬達自己發出的電流：馬達 → Q3 → GND → Q4 → 馬達</td><td>很快停下</td></tr>
      <tr><th scope="row">滑行（自由停）</th><td>全部關閉</td><td>兩端都斷開</td><td>沒有路徑</td><td>靠慣性慢慢停</td></tr>
      <tr><th scope="row">直通短路（禁止）</th><td>Q1、Q3 或 Q2、Q4</td><td>—</td><td>+V → Q1 → Q3 → GND，不經過馬達</td><td>大電流，燒毀開關或電源</td></tr>
    </tbody></table></div>

  <h3>煞車為什麼停得快</h3>
  <div class="prose">
    <p>馬達轉動時，本身就是一台發電機，會產生<a href="dc-motor-b01.html#dynamics">反電動勢</a>。煞車時 Q3、Q4 把馬達兩端都接到 GND，等於把這台發電機的輸出短路：它發出的電流在「馬達 → Q3 → GND → Q4 → 馬達」這個小圈裡流，方向和原本驅動時相反，產生的轉矩也和轉向相反，把馬達拉停。轉得越快，反電動勢越大，煞車力越強；轉動的能量最後變成線圈和電晶體上的熱。滑行時沒有這個迴路，馬達只靠摩擦慢慢停。</p>
  </div>

  <h3>PWM 關閉的那一段，電流跑去哪裡</h3>
  <div class="prose">
    <p>用 PWM 調速時，開關每秒開關幾百到幾萬次。在「關」的那一小段時間，線圈的電流不會立刻消失（問題 2 的電感特性），一定要有路可走：</p>
    <ul>
      <li><b>快衰減</b>：像 L298N 把 ENA 拉低那樣，四個開關全部關閉。電流只能經過二極體 D3、D2 流回電源（圖中「PWM 關閉的瞬間」那一格），電流下降得快。</li>
      <li><b>慢衰減</b>：關掉 Q1、改打開 Q3，讓下面兩個開關都導通。電流在下半圈繞，和煞車同一條路，下降得慢，轉速比較平穩。TB6612FNG 等晶片可以這樣控制。</li>
    </ul>
    <p>不管哪一種，都一定要有二極體或另一個開關給電流出路。所以 H 橋的每一個開關旁邊，都並著一顆二極體。</p>
  </div>

  <h3>對照 L298N 的腳位</h3>
  <div class="prose"><p>L298N 的每一側（OUT1 或 OUT2）是一組上下開關，由一支輸入腳控制：IN1 為 HIGH 時，左側的上開關導通，OUT1 接到 +V；IN1 為 LOW 時，左側的下開關導通，OUT1 接到 GND。ENA 為 LOW 時，四個開關全部關閉。腳位的接法見<a href="motor-controllers-b01.html#enable">控制器講義的 ENA 與 ENB</a>。</p></div>
  <div class="tbl"><table>
    <thead><tr><th>ENA</th><th>IN1</th><th>IN2</th><th>導通的開關</th><th>狀態</th></tr></thead>
    <tbody>
      <tr><td>HIGH</td><td>HIGH</td><td>LOW</td><td>Q1、Q4</td><td>正轉</td></tr>
      <tr><td>HIGH</td><td>LOW</td><td>HIGH</td><td>Q2、Q3</td><td>反轉</td></tr>
      <tr><td>HIGH</td><td>LOW</td><td>LOW</td><td>Q3、Q4</td><td>煞車（快停）</td></tr>
      <tr><td>HIGH</td><td>HIGH</td><td>HIGH</td><td>Q1、Q2</td><td>煞車（快停，兩端都接 +V）</td></tr>
      <tr><td>LOW</td><td>任意</td><td>任意</td><td>全部關閉</td><td>滑行（自由停）</td></tr>
    </tbody></table></div>
  <div class="prose">
    <p>因為一支輸入腳同時決定同一側的上下兩個開關（一個導通，另一個一定關閉），L298N 的同一側不會同時導通，程式寫錯也不會直通短路。用四顆電晶體自己搭 H 橋就沒有這層保護：必須自己確保同一側不會同時打開，而且切換時要先兩個都關閉一小段時間，稱為<span class="term">死區時間</span>，因為電晶體關閉需要一點時間。</p>
    <p>L298N 為什麼會吃掉電壓？電流一定要經過兩個開關（一個上、一個下）。L298N 的雙極性電晶體每個約掉 1 V，所以馬達拿到的電壓比電池少約 2 V，電流越大掉越多，這些電壓都變成散熱片上的熱（P = 壓降 × 電流）。TB6612FNG 用 MOSFET，上下合計的導通電阻約 0.5 Ω，1 A 時只掉約 0.5 V。這就是<a href="tt-motor-b01.html#power">TT 兩輪車改用 7.4 V 供電</a>的原因。</p>
  </div>
  <div class="recap"><p><b>重點回顧</b></p><ul>
    <li>Q1＋Q4 正轉、Q2＋Q3 反轉；下面兩個一起導通是煞車；全部關閉是滑行。</li>
    <li>同一側上下同時導通是直通短路，絕對禁止；L298N 的設計會自動避開。</li>
    <li>PWM 關閉時，線圈電流經二極體（快衰減）或下面兩個開關（慢衰減）繼續流。</li>
    <li>L298N 的兩個開關約吃掉 2 V；MOSFET 晶片的壓降小很多。</li>
  </ul></div>
</section>

<section id="wiring">
  <h2>正確接法：大電流不經過 Arduino</h2>
  <p class="intro"><b>這一節回答</b>：把前面的原理放在一起，一台用 Arduino 控制馬達的作品，電源和地線要怎麼接？</p>
  <p class="key">分成兩個迴路：大電流迴路是「電池 → 驅動板 → 馬達 → 驅動板 → 電池」，不經過 Arduino；Arduino 只送訊號，兩邊用一條 GND 共地。</p>
  <div class="fig"><svg viewBox="0 0 900 360" role="img" aria-label="正確的供電接線方塊圖：電池正極接 L298N 的 12V 端子，L298N 的 OUT1、OUT2 接馬達，L298N 的 GND 接回電池負極，構成橘色的大電流迴路。Arduino 由 USB 供電，只用藍色訊號線 IN1、IN2、ENA 連到 L298N，另有一條 GND 與 L298N 共地。電池端並 100 µF 電容，馬達端子並 0.1 µF 電容">
    <rect class="box" x="40" y="60" width="150" height="110" rx="6"/><text x="115" y="104" text-anchor="middle">電池</text><text class="s" x="115" y="124" text-anchor="middle">例如 7.4 V</text>
    <text x="196" y="80">+</text><text x="196" y="152">−</text>
    <rect class="box" x="330" y="50" width="220" height="140" rx="6"/><text x="440" y="110" text-anchor="middle">L298N 驅動板</text><text class="s" x="440" y="130" text-anchor="middle">H 橋</text>
    <text class="p" x="338" y="80">12V</text><text class="p" x="338" y="160">GND</text><text class="p" x="542" y="90" text-anchor="end">OUT1</text><text class="p" x="542" y="140" text-anchor="end">OUT2</text>
    <circle class="mtr" cx="730" cy="115" r="34"/><text x="730" y="120" text-anchor="middle">M</text>
    <rect class="box" x="330" y="250" width="220" height="80" rx="6"/><text x="440" y="285" text-anchor="middle">Arduino Uno</text><text class="s" x="440" y="305" text-anchor="middle">USB 供電</text>
    <path class="wire" d="M190 76H330M190 156H330M550 86H700M550 136H700"/>
    <path class="wire" d="M265 76V110M253 110H277M253 118H277M265 118V156"/><text class="s" x="282" y="120">100 µF</text>
    <path class="wire" d="M640 86V107M628 107H652M628 113H652M640 113V136"/><text class="s" x="610" y="170">0.1 µF</text>
    <path class="pc" d="M210 66H310" marker-end="url(#aC)"/><path class="pc" d="M570 76H680" marker-end="url(#aC)"/><path class="pc" d="M680 146H570" marker-end="url(#aC)"/><path class="pc" d="M310 166H210" marker-end="url(#aC)"/>
    <text class="cc" x="440" y="30" text-anchor="middle">大電流迴路：電池 → L298N → 馬達 → L298N → 電池（不經過 Arduino）</text>
    <path class="pb" d="M460 250V196" marker-end="url(#aB)"/><text class="cb" x="470" y="228">IN1、IN2、ENA（訊號）</text>
    <path class="wire" d="M330 156H300V290H330" style="stroke-dasharray:6 4"/><text class="s" x="292" y="230" text-anchor="end">共地：只接 GND</text><text class="s" x="292" y="246" text-anchor="end">（不接正極）</text>
  </svg>
  <p class="cap"><b>怎麼看這張圖</b>：先找橘色那一圈，馬達的大電流只在電池、L298N、馬達之間流。Arduino 只用藍色箭頭送訊號，再用虛線那條 GND 和 L298N 共地，讓訊號有共同的零點。</p></div>
  <ol>
    <li>馬達用獨立的電池或電源供應器。電壓配合馬達；電流要大於所有馬達「同時啟動」的電流總和。</li>
    <li>驅動板的 GND 接電池負極，也接 Arduino 的 GND（共地）。大電流的回程直接回電池，不要經過 Arduino 的 GND 腳位。</li>
    <li>驅動板的電源輸入端並一顆 100–470 µF 的電解電容，注意正負極，補上啟動瞬間的大電流。</li>
    <li>每顆有刷馬達的兩個端子之間焊一顆 0.1 µF 陶瓷電容，降低電刷雜訊。</li>
    <li>大電流的線用粗一點的線（例如 20–22 AWG）。杜邦線只用在訊號：它的接觸電阻大，流過 1 A 以上會發熱、壓降大。</li>
    <li>如果電池也接到 Arduino 的 VIN 或 5V，上傳程式前先關掉電池，避免兩個電源互相灌電，見<a href="tt-motor-b01.html#power">TT 兩輪車的供電</a>。</li>
  </ol>
</section>

<section id="estimate">
  <h2>估算你的馬達要多少電流</h2>
  <p class="intro"><b>這一節回答</b>：手上的馬達沒有規格表，要怎麼知道該準備多大的電源和驅動板？</p>
  <p class="key">用三用電表量馬達兩端的電阻 R，<b>啟動（堵轉）電流約為 V ÷ R</b>。驅動板和電源要撐得住這個電流，不能只看運轉時的電流。</p>
  <ol>
    <li>三用電表切到電阻檔，量馬達兩個端子之間的電阻。用手慢慢轉動轉軸，多量幾個位置，取最小的讀值（換向器的位置不同，讀值會變）。</li>
    <li>啟動電流 ≈ 電源電壓 ÷ 電阻。例：量到 4 Ω，用 6 V 供電，啟動電流約 1.5 A。</li>
    <li>運轉電流通常只有啟動電流的幾分之一（空轉時更小），可以把電表串在電路裡實測。</li>
    <li>驅動板每個通道的電流上限要大於啟動電流；電源要能供應所有馬達同時啟動的總電流。</li>
  </ol>
  <div class="tbl"><table>
    <thead><tr><th>情境</th><th>估算</th><th>結論</th></tr></thead>
    <tbody>
      <tr><th scope="row">一顆小馬達（假設量到 5 Ω，6 V）</th><td>啟動約 1.2 A</td><td>I/O 腳位不行，USB 的 5V 也不行；L298N 每通道 2 A 可以</td></tr>
      <tr><th scope="row">兩顆同時啟動</th><td>約 2.4 A</td><td>電池要能瞬間給 2.4 A 以上。兩顆 18650 鋰電池串聯可以；9 V 方塊電池內阻大，不適合</td></tr>
      <tr><th scope="row">一顆 MG996R 舵機</th><td>啟動 2 A 以上（典型值）</td><td>一定要用獨立的 5–6 V 電源，見<a href="mg996r-servo-b01.html#power">MG996R 的供電</a></td></tr>
    </tbody></table></div>
  <div class="prose"><p>這些都是估算。實際電流還會被電池內阻、導線和驅動板的壓降拉低一些，比 V ÷ R 小；用 V ÷ R 來選零件，結果會比較保守、比較安全。</p></div>
</section>

<section id="myth">
  <h2>常見誤會</h2>
  <div class="recap myth"><p><b>常見誤會</b></p><ul>
    <li>「電源標 2 A，接上 1 A 的馬達會被灌太多電流燒掉」：不對。電流由負載決定，電源標示的是它<b>最多</b>能給多少。只要電壓對，電源的電流上限越大越好。</li>
    <li>「在馬達前面串一顆電阻，就能直接接腳位」：不對。電阻會分走電壓，馬達更轉不動；而且電流還是經過腳位，限制在 40 mA 以內，馬達幾乎沒有轉矩。</li>
    <li>「共地會讓兩個電源短路」：不對。共地只接負極，讓兩邊有共同的零點；不能接在一起的是不同電壓的正極。</li>
    <li>「電子從電池衝出來，一路跑到馬達」：不完全對。電子在導線裡走得很慢，每秒不到 1 mm；是整條導線裡的電子同時被推動，能量才一下子傳到馬達。</li>
    <li>「L298N 有保護，怎麼接都不會燒」：不完全對。它的設計能避免同一側直通，也有過熱保護，但不會限制堵轉電流。馬達長時間卡住，它會一直很燙，甚至過熱關閉。</li>
  </ul></div>
</section>

<section id="terms">
  <h2>名詞</h2>
  <dl class="gloss">
    <dt>電流</dt><dd>每秒流過導線截面的電荷量，單位安培（A）。</dd>
    <dt>慣例電流</dt><dd>電路圖上規定的電流方向：從正極流向負極。金屬裡電子的實際移動方向和它相反。</dd>
    <dt>電壓</dt><dd>兩點之間的電位差，是推動電流的「推力」，單位伏特（V）。</dd>
    <dt>迴路</dt><dd>電流從電源正極出發、經過負載、回到同一電源負極的完整路徑。迴路上每一段的電流都相同。</dd>
    <dt>共地</dt><dd>把兩個電源的負極（GND）接在一起，讓訊號有共同的零點。</dd>
    <dt>地彈</dt><dd>大電流流過共用的 GND 線，造成 GND 本身的電壓跟著跳動，干擾邏輯訊號。</dd>
    <dt>內阻</dt><dd>電源、導線、接頭本身的電阻。電流越大，內阻造成的壓降越大。</dd>
    <dt>啟動電流／堵轉電流</dt><dd>馬達靜止時沒有反電動勢，電流只受線圈電阻限制，約為 V ÷ R，是運轉電流的好幾倍。</dd>
    <dt>反電動勢</dt><dd>馬達轉動時像發電機一樣產生的電壓，方向和電源相反，會限制運轉時的電流。</dd>
    <dt>電感</dt><dd>線圈的特性：電流不肯突然改變。切斷電流時會產生 V = L × di/dt 的電壓。</dd>
    <dt>飛輪二極體</dt><dd>反向並在線圈兩端的二極體，斷電時讓線圈電流有路可走，避免電壓尖峰。也叫續流二極體。</dd>
    <dt>低電壓偵測（BOD）</dt><dd>微控制器的保護功能：電源電壓低於設定值（Uno 約 2.7 V）時讓晶片重開機。</dd>
    <dt>MOSFET</dt><dd>一種電晶體，閘極加電壓就能讓汲極和源極之間導通，閘極幾乎不吃電流。</dd>
    <dt>邏輯準位 MOSFET</dt><dd>閘極只要 5 V（或 3.3 V）就能完全導通的 MOSFET，可以直接由 Arduino 驅動。</dd>
    <dt>H 橋</dt><dd>四個開關排成 H 形的電路，可以讓電流從兩個方向流過馬達，控制正反轉、煞車與滑行。</dd>
    <dt>直通</dt><dd>H 橋同一側的上下開關同時導通，電源直接短路到 GND。</dd>
    <dt>死區時間</dt><dd>切換同一側的上下開關時，兩個都先關閉的一小段時間，用來避免直通。</dd>
    <dt>快衰減／慢衰減</dt><dd>PWM 關閉時線圈電流的兩種去處：經二極體流回電源（快），或經下面兩個開關在馬達裡繞（慢）。</dd>
  </dl>
</section>

<nav class="crumb" aria-label="回上層"><a href="index.html">← 回教材索引</a>　<a href="#">↑ 回頁首</a></nav>
<footer>本頁的數值為典型值與估算，用來說明原理。Arduino Uno（ATmega328P）的電流上限以 Microchip 規格書為準；馬達的電阻、電感與啟動電流請用電表量測或查規格表。波形圖為示意，不是實測。</footer>
<nav class="backbar" aria-label="快速移動"><a href="#">↑ 頂端</a><a href="index.html">索引</a></nav>
</div>
</body>
</html>
'''
open(out, 'w', encoding='utf-8', newline='').write(page.replace('\n', '\r\n'))
print('ok', len(page))
