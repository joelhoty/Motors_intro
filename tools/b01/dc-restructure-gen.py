# 重排 dc-motor-b01.html 的無刷馬達內容（一次性）：
#   1. 「結構與原理」裡的無刷零件對照與「只有兩條線的無刷馬達」搬回無刷章節，原處只留一段說明與連結
#   2. 原本的「有刷馬達與無刷馬達」一節移到「閉迴路控制」之後，拆成兩節：
#      #brushless「無刷馬達：結構與原理」、#bldc-control「無刷馬達：用 Arduino 控制」
#   3. 更新章節導覽、文中的前後指涉、常見誤會與重點回顧的分配
# 用法：python -I tools/b01/dc-restructure-gen.py dc-motor-b01.html
import sys, re
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
NL = '\r\n'
assert 'id="bldc-control"' not in s, '已經重排過'

def rep(o, n, src=None):
    global s
    t = s if src is None else src
    assert t.count(o) == 1, o
    t = t.replace(o, n)
    if src is None: s = t
    return t

# ---------- 1. 從「結構與原理」取出無刷段落 ----------
a = s.index('  <div class="prose">' + NL + '    <h3 id="bldc-parts">')
e = s.index('  <div class="prose">' + NL + '    <h3>定子：固定的磁場</h3>')
moved = s[a:e]
k2 = moved.index('  <div class="prose">' + NL + '    <h3 id="bldc-2wire">')
kc = moved.index('  <div class="prose">' + NL + '    <p>無刷馬達的擬真剖面、外轉子型的樣子')
parts, twowire = moved[:k2], moved[k2:kc]
stub = ('  <div class="prose">' + NL +
        '    <p>無刷馬達裡面也是磁鐵、矽鋼片鐵芯和銅線圈，只是線圈和磁鐵的位置對調，後端也沒有換向器和碳刷，'
        '見<a href="#bldc-parts">無刷馬達：同樣的零件，位置對調</a>。這一節接下來的定子、轉子、換向器與電刷，講的都是<b>有刷馬達</b>。</p>' + NL +
        '  </div>' + NL + NL)
s = s[:a] + stub + s[e:]
rep('下圖把它沿著轉軸剖開。看完再對照<a href="#bldc-parts">無刷馬達</a>。</p>',
    '下圖把它沿著轉軸剖開。無刷馬達的構造放在後面的<a href="#brushless">無刷馬達：結構與原理</a>。</p>')

# 搬走的文字：改掉「上圖」「後面」這類位置指涉
parts = rep('下圖是最常見的內轉子型（電腦風扇、無人機用的是磁鐵在外圈轉動的外轉子型），畫法、方向和比例都和上圖相同。',
            '下圖是最常見的內轉子型（電腦風扇、無人機用的是磁鐵在外圈轉動的外轉子型），畫法、方向和比例都和<a href="#structure">結構與原理</a>一節的有刷馬達縱剖簡圖相同。', parts)
parts = rep('和上圖同方向同比例', '和有刷馬達的縱剖簡圖同方向同比例', parts)
parts = rep('<b>怎麼看這張圖：</b>和上面的有刷馬達對照著看。', '<b>怎麼看這張圖：</b>和<a href="#structure">結構與原理</a>一節的有刷馬達縱剖簡圖對照著看。', parts)
parts = rep('磁鐵在上圖是定子、在這張圖是轉子，位置對調了。', '磁鐵在有刷馬達是定子、在這裡是轉子，位置對調了。', parts)
parts = rep('<th>有刷</th><th>無刷（三相）</th>', '<th>有刷</th><th>無刷（三相）</th>', parts)
twowire = rep('也就是上面第一張縱剖圖。', '也就是<a href="#structure">結構與原理</a>一節的縱剖簡圖。', twowire)
twowire = rep('（見上圖右）', '（見前面橫剖簡圖的右圖）', twowire)
twowire = rep('（見後面的<a href="#dynamics">反電動勢</a>）', '（見<a href="#dynamics">反電動勢</a>）', twowire)
twowire = rep('也可以用前面的 MOSFET 低側開關做 PWM', '也可以用<a href="#drive">驅動</a>一節的 MOSFET 低側開關做 PWM', twowire)

# ---------- 2. 取出原本的無刷章節並拆成兩節 ----------
b0 = s.index('<!-- ============ 1c 有刷與無刷 ============ -->')
b1 = s.index('</section>', b0) + len('</section>' + NL)
old = s[b0:b1]
s = s[:b0] + s[b1:].lstrip(NL)
P = old.index('  <div class="prose">' + NL + '    <h3>用 Arduino 控制無刷馬達：三種方式</h3>')
part1, part2 = old[:P], old[P:]

# part1：標題與開場
part1 = rep('<!-- ============ 1c 有刷與無刷 ============ -->', '<!-- ============ 4b 無刷：結構與原理 ============ -->', part1)
part1 = rep('  <h2>有刷馬達與無刷馬達</h2>', '  <h2>無刷馬達：結構與原理</h2>', part1)
part1 = rep('<p class="q"><b>這一節回答：</b>無人機、電腦風扇用的「無刷馬達」和 TT 馬達裡的有刷馬達差在哪裡？沒有碳刷，電流要怎麼換向？Arduino 要怎麼控制它？</p>',
            '<p class="q"><b>這一節回答：</b>無人機、電腦風扇用的「無刷馬達」和 TT 馬達裡的有刷馬達，構造差在哪裡？沒有碳刷，電流要怎麼換向？驅動器裡面在做什麼？'
            '前面講過的反電動勢、H 橋與 PWM，在無刷馬達上會再用到一次。</p>', part1)
# 零件對照（簡圖）放在擬真剖面之前
part1 = rep('    <h3>無刷馬達的縱剖</h3>' + NL + '    <p>下圖是內轉子型無刷馬達（磁鐵轉子在裡面、線圈在外面），和前面有刷馬達的縱剖圖用同樣的比例與方向畫，可以對照著看。</p>' + NL + '  </div>' + NL,
            '  </div>' + NL + NL + parts +
            '  <div class="prose">' + NL +
            '    <h3>擬真縱剖：從出力軸到後端</h3>' + NL +
            '    <p>把上面的簡圖換成接近實物的畫法：下圖是內轉子型無刷馬達，和<a href="#cutaway">擬真剖面圖</a>一節的有刷馬達縱剖用同樣的比例與方向畫，可以對照著看。</p>' + NL +
            '  </div>' + NL, part1)
part1 = rep('<h3>無刷馬達的橫剖：內轉子與外轉子</h3>', '<h3>擬真橫剖：內轉子與外轉子</h3>', part1)
part1 = rep('<b>內轉子</b>就是上一張圖：', '<b>內轉子</b>就是上一張擬真縱剖圖：', part1)

# 常見誤會、重點回顧分給兩節
myth_old = old[old.index('  <div class="myth">'):]
lis = re.findall(r'      <li>.*?</li>', myth_old[:myth_old.index('</ul>')])
rec_block = myth_old[myth_old.index('  <div class="recap">'):]
rlis = re.findall(r'      <li>.*?</li>', rec_block)
def box(cls, title, items):
    return (f'  <div class="{cls}">' + NL + f'    <h4>{title}</h4>' + NL + '    <ul>' + NL + NL.join(items) + NL + '    </ul>' + NL + '  </div>' + NL)
m1 = [l for l in lis if any(k in l for k in ('接上電池就會轉', '3 條線的馬達', 'KV 值越高', '舵機裡面'))]
m2 = [l for l in lis if l not in m1]
r1 = [l for l in rlis if '有刷：2 條線' not in l]
r2 = [l for l in rlis if '有刷：2 條線' in l] + [
    '      <li>Arduino 不直接切換三相電流：ESC 用舵機脈波、內建驅動器用 PWM／DIR／FG、FOC 驅動板用程式庫。</li>',
    '      <li>正反轉靠驅動器把換相順序倒過來；程式要「先停下來，再換方向」。</li>']
assert len(m1) == 4 and len(m2) == 2 and len(r1) == 4, (len(m1), len(m2), len(r1))
part1 = part1.rstrip() + NL + NL + twowire.rstrip() + NL + box('myth', '常見誤會', m1) + box('recap', '重點回顧', r1) + '</section>' + NL

# part2：控制
part2_body = part2[:part2.index('  <div class="myth">')]
part2 = ('<!-- ============ 4c 無刷：用 Arduino 控制 ============ -->' + NL +
         '<section id="bldc-control">' + NL +
         '  <h2>無刷馬達：用 Arduino 控制</h2>' + NL +
         '  <div class="prose">' + NL +
         '    <p class="q"><b>這一節回答：</b>Arduino 要透過什麼驅動器讓無刷馬達轉、調速、正反轉？三種常見的組合各怎麼接、程式怎麼寫？該選有刷還是無刷？</p>' + NL +
         '  </div>' + NL + part2_body + box('myth', '常見誤會', m2) + box('recap', '重點回顧', r2) + '</section>' + NL)
part2 = rep('    <h3>用 Arduino 控制無刷馬達：三種方式</h3>', '    <h3>三種控制方式</h3>', part2)

# ---------- 3. 放到「閉迴路控制」之後 ----------
anchor = '<!-- ============ 5 Arduino ============ -->'
rep(anchor, part1 + NL + part2 + NL + anchor)

# ---------- 4. 導覽與開場說明 ----------
rep('<a href="#brushless">有刷與無刷</a><a href="#dynamics">馬達特性</a><a href="#drive">驅動</a><a href="#control">閉迴路控制</a>',
    '<a href="#dynamics">馬達特性</a><a href="#drive">驅動</a><a href="#control">閉迴路控制</a><a href="#brushless">無刷：原理</a><a href="#bldc-control">無刷：控制</a>')
rep('兩者的詳細比較見<a href="#brushless">「有刷與無刷」</a>一節。',
    '無刷馬達的構造、原理與控制放在最後兩節：<a href="#brushless">無刷馬達：結構與原理</a>、<a href="#bldc-control">無刷馬達：用 Arduino 控制</a>。')
# H 橋一節補一句指向無刷的正反轉
rep('    <h3>要能正反轉：H 橋</h3>' + NL,
    '    <h3>要能正反轉：H 橋</h3>' + NL + '    <p class="s-note">（這裡講的是有刷馬達；無刷馬達的正反轉見<a href="#bldc-reverse">無刷馬達的正反轉控制</a>。）</p>' + NL)
s = s.replace('<p class="s-note">', '<p>')

rep('無刷馬達在「有刷與無刷」一節說明。', '無刷馬達放在最後兩節，說明它的構造、換相原理與 Arduino 控制方式。')
assert s.count('<section id="brushless">') == 1 and s.count('<section id="bldc-control">') == 1
assert s.index('<section id="control">') < s.index('<section id="brushless">') < s.index('<section id="bldc-control">') < s.index('<section id="arduino">')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
