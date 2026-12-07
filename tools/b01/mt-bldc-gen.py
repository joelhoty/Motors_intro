# 在 motor-types-b01.html 加入「無刷直流馬達」一節（放在 TT 馬達之後），並更新總表、比較表、怎麼選、名詞總表。
# 六步換相實驗沿用 dc-motor-b01.html 的同一套 SVG 與程式。
# 用法：python -I tools/b01/mt-bldc-gen.py motor-types-b01.html dc-motor-b01.html
#       再依 tools/b01/motor-types-md.js 的說明產生 md
import sys, re
p, dcp = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8', newline='').read()
dc = open(dcp, encoding='utf-8', newline='').read()
NL = '\r\n'
assert '<section id="bldc">' not in s, '已經加過：先 git checkout motor-types-b01.html 再執行'

def rep(o, n, cnt=1):
    global s
    assert s.count(o) == cnt, (s.count(o), o)
    s = s.replace(o, n)

def block_at(t, k):
    """從 t[k] 開始的 <div ...> 到配對的 </div>"""
    d = 0
    for m in re.finditer(r'<div\b|</div>', t[k:]):
        d += -1 if m.group() == '</div>' else 1
        if d == 0:
            return t[k:k + m.end()]
    raise ValueError

# ---------- 從直流馬達講義取出六步換相實驗 ----------
k = dc.index('  <div class="bench">' + NL + '    <div class="bench-title"><h3>六步換相實驗</h3>')
bench = block_at(dc, k)
title_end = bench.index('</div>', bench.index('bench-title')) + len('</div>')
how = re.search(r'    <p class="how">.*?</p>' + NL, bench).group()
body = bench[title_end:bench.index(how)]
kids = []
t = body
while '<div' in t:
    j = t.index('<div'); b = block_at(t, j); kids.append(b); t = t[j + len(b):]
assert len(kids) == 2
how2 = how.replace('這個模型的轉子只有一對磁極，所以六步剛好轉一圈；真實馬達通常有好幾對（見下方的電角度）。',
                   '這個模型的轉子只有一對磁極，所以六步剛好轉一圈；真實馬達通常有好幾對磁極，六步只轉一小段，要重複很多次才轉完一圈。')
assert how2 != how
col = '<div style="min-width:0;display:flex;flex-direction:column;gap:14px">'
kids = [col + x[len('<div>'):] for x in kids]
bench_mt = (bench[:title_end].replace('<span>二極轉子的簡化模型 · 慢動作</span>', '<span>二極轉子的簡化模型 · 慢動作 · 和直流馬達專篇同一個實驗</span>') + NL
            + how2 + '    <div class="two">' + NL + '      ' + kids[0] + NL + '      ' + kids[1] + NL + '    </div>' + NL + '  </div>' + NL)
sk = dc.index('<script>' + NL + '/* 六步換相實驗')
script = dc[sk:dc.index('</script>', sk) + len('</script>')]

# ---------- 新的一節 ----------
L = []
a = L.append
a('<section id="bldc">')
a('  <h2>無刷直流馬達</h2>')
a('  <p class="key">線圈在外圈不動、磁鐵在中間轉，沒有碳刷和換向器。換向改由外面的驅動器負責，所以一定要「馬達＋驅動器」一起用；換來的是壽命長、效率高、可以轉得很快。</p>')
a('  <p class="ask"><b>這一節回答：</b>無人機、電腦風扇、電動滑板用的無刷馬達，和前面的有刷直流馬達差在哪？沒有碳刷，電流怎麼換向？Arduino 要透過什麼才能讓它轉、調速、反轉？</p>')
a('  <div class="prose">')
a('    <h3>構造：線圈和磁鐵的位置對調</h3>')
a('    <p>把<a href="#dc">有刷直流馬達</a>的零件對調過來，就是無刷馬達。有刷馬達的磁鐵貼在機殼上不動、線圈在轉子上轉；無刷馬達反過來，<b class="term">線圈</b>繞在外圈固定的定子鐵芯上，<b class="term">永久磁鐵</b>裝在轉子上。'
  '線圈不動，電就可以用一般的導線直接接進去，不再需要會磨耗的碳刷與換向器，這就是「無刷」的意思。</p>')
a('    <p>定子的線圈分成三組，稱為 U、V、W 三<b class="term">相</b>，所以馬達通常有 3 條粗的動力線。有些型號另外有 5 條細線，接到馬達裡的三顆<b class="term">霍爾感測器</b>，用來告訴驅動器轉子轉到哪裡。'
  '常見的形式有兩種：<b class="term">內轉子</b>的磁鐵在中間轉，像一般馬達；<b class="term">外轉子</b>把磁鐵貼在外面的杯形外殼內側，整個外殼一起轉，無人機馬達就是這種，外殼轉動很容易看到。</p>')
a('    <h3>運作：驅動器在對的時候切換線圈</h3>')
a('    <p>有刷馬達靠換向器在固定的角度把電流反向，轉子才會一直追不到磁極。無刷馬達沒有換向器，這件事交給馬達外面的<b class="term">驅動器</b>做，稱為<b class="term">電子換向</b>：</p>')
a('    <ol>')
a('      <li>驅動器每次讓兩相線圈通電（一相電流流進、一相流出，第三相不接），兩組線圈的磁場合成一個方向。</li>')
a('      <li>轉子的磁鐵被這個磁場吸過去。</li>')
a('      <li>轉子快要對齊時，驅動器換下一組線圈通電，磁場往前跳 60°，又跑到轉子前面。</li>')
a('      <li>三相有六種「兩相通電」的組合，依序輪一次，磁場就轉了一圈，稱為<b class="term">六步換相</b>。</li>')
a('    </ol>')
a('    <p>驅動器怎麼知道「快要對齊了」？有霍爾感測器的馬達，三顆感測器的高低組合有六種，剛好對應六步，看到碼變了就換下一步。沒有感測器的馬達，驅動器量「沒通電那一相」上的<b class="term">反電動勢</b>來推算轉子位置；'
  '轉子不轉就沒有反電動勢，所以這種馬達起步與低速比較弱。</p>')
a('    <p>下面的實驗把六步一格一格畫出來：左邊是馬達，右邊是驅動器裡的 6 個開關。這和<a href="#industrial">工業伺服</a>的三相線圈是同一個原理，工業伺服再加上高解析度的編碼器，把電流控制得更平順。</p>')
a('  </div>')
a('  <div class="prose">')
a('    <h3>動手試</h3>')
a('  </div>')
a(bench_mt.rstrip(NL))
a('  <div class="prose">')
a('    <ul class="try">')
a('      <li><b>操作</b>按「播放中」讓它停下，再一直按「下一步」。<br><b>現象</b>每一步只有兩相的線圈變亮，橘色箭頭往前跳 60°，轉子跟著轉 60°；右邊亮起的永遠是一相的上開關加另一相的下開關。<br><b>原因</b>「＋」的那一相接 +V、「−」的那一相接 GND，第三相不接，電流就從一相流進、另一相流出。</li>')
a('      <li><b>操作</b>看右邊讀數的「霍爾 H1 H2 H3」，同時按「下一步」。<br><b>現象</b>每換一步，三個位元只變一個；六步剛好六種碼，不重複。<br><b>原因</b>驅動器就是用這組碼查表，決定下一步該讓哪兩相通電。</li>')
a('      <li><b>操作</b>切到「反轉」。<br><b>現象</b>同樣的霍爾碼，通電的組合換成電流方向相反的那一組，箭頭改在轉子後面，轉子倒著轉。<br><b>原因</b>無刷馬達的正反轉是驅動器把換相順序倒過來，不是像有刷馬達那樣把電源正負對調。</li>')
a('      <li><b>操作</b>拉 PWM 佔空比。<br><b>現象</b>轉速跟著變，但通電的順序不變。<br><b>原因</b>換相決定「往哪個方向推」，PWM 決定「推多大力」。驅動器對通電的上開關做 PWM，和有刷馬達的 H 橋調速是同一個方法。</li>')
a('    </ul>')
a('    <h3>控制：Arduino 透過驅動器下命令</h3>')
a('    <p>Arduino 的腳位推不動馬達，更不能自己快速切換三相電流，所以一定要有驅動器。常見的組合有三種：</p>')
a('  </div>')
a('  <div class="tbl"><table style="min-width:680px">')
a('    <thead><tr><th></th><th>模型用 ESC＋無刷馬達</th><th>內建驅動器的無刷馬達</th><th>FOC 驅動板＋雲台馬達</th></tr></thead>')
a('    <tbody>')
a('      <tr><th scope="row">常見用途</th><td>無人機、遙控車、螺旋槳</td><td>風扇、小型減速馬達、自走車</td><td>雲台、機械手臂關節、平衡車</td></tr>')
a('      <tr><th scope="row">馬達的線</th><td>3 條動力線接 ESC</td><td>電源 2 條＋PWM、DIR、FG 等訊號線</td><td>3 條動力線＋編碼器</td></tr>')
a('      <tr><th scope="row">Arduino 送什麼</th><td>和舵機一樣的 50 Hz 脈波：1000 µs 停、2000 µs 全速</td><td><code>analogWrite</code> 調速，一支腳位決定方向</td><td>程式庫（例如 SimpleFOC）直接設定速度或角度</td></tr>')
a('      <tr><th scope="row">Arduino 寫法</th><td class="m">Servo.h 的 writeMicroseconds()</td><td class="m">analogWrite() ＋ digitalWrite()</td><td class="m">SimpleFOC</td></tr>')
a('      <tr><th scope="row">能不能反轉</th><td>一般 ESC 不行，對調任意兩條動力線改方向；車用 ESC 可設定雙向</td><td>可以，改 DIR 腳位</td><td>可以，給負的速度</td></tr>')
a('      <tr><th scope="row">能不能定位</th><td>不能</td><td>不能（FG 只能算轉速）</td><td>可以</td></tr>')
a('    </tbody></table></div>')
a('  <div class="prose">')
a('    <p>最常見的是第一種。ESC 上電時要先收到「停止」的脈波才會解鎖，所以程式在 <code>setup()</code> 裡先送 1000 µs、等幾秒，之後再加速：</p>')
a('  </div>')
a('  <pre class="code">#include &lt;Servo.h&gt;')
a('Servo esc;                         // ESC 當成舵機來控制')
a('void setup() {')
a('  esc.attach(9);                   // 訊號線接 D9')
a('  esc.writeMicroseconds(1000);     // 先送「停止」，讓 ESC 解鎖')
a('  delay(3000);')
a('}')
a('void loop() {')
a('  int us = map(analogRead(A0), 0, 1023, 1000, 2000);  // 可變電阻調速')
a('  esc.writeMicroseconds(us);')
a('}</pre>')
a('  <div class="prose">')
a('    <p>接線時 ESC 的粗紅黑線接電池，3 條動力線接馬達，細的三線插頭只接訊號與 GND 到 Arduino（中間的紅線是 ESC 輸出的 5 V，Arduino 已經有電源時不要再接）。'
  '正式運轉前<b>先拆下螺旋槳</b>測試。三種方式的接線、程式與正反轉的寫法，見<a href="dc-motor-b01.html#bldc-control">直流馬達專篇：無刷馬達用 Arduino 控制</a>。</p>')
a('  </div>')
a('  <div class="myth">')
a('    <h4>常見誤會</h4>')
a('    <ul>')
a('      <li><b>「無刷馬達接上電池就會轉。」</b>不會。它沒有換向器，直接接電只會讓某兩相一直通電，轉子被吸住不動，線圈還會發燙。一定要接驅動器。</li>')
a('      <li><b>「3 條線的馬達就是步進馬達。」</b>不一定。模型用的無刷馬達也是 3 條線，但線比較粗、轉得很快，要用 ESC 而不是步進驅動模組。</li>')
a('      <li><b>「只有兩條線的就一定是有刷馬達。」</b>不一定。有些風扇與減速馬達把驅動電路做在馬達裡面，外面只看到兩條電源線，接反不會反轉，也不能用 H 橋控制方向。分辨方法見 <a href="tt-motor-b01.html#brushed-check">TT 馬達講義</a>。</li>')
a('      <li><b>「KV 值越高，馬達越有力。」</b>不對。KV 是每伏特的無載轉速（rpm/V）。KV 高代表轉得快，但每安培產生的轉矩比較小；要推大螺旋槳反而選 KV 低的。</li>')
a('    </ul>')
a('  </div>')
a('  <div class="prose">')
a('    <h3>優點、限制與用途</h3>')
a('  </div>')
a('  <div class="tbl"><table class="pc"><thead><tr><th>優點</th><th>限制</th><th>常見用途</th></tr></thead><tbody><tr>'
  '<td>沒有碳刷，不磨耗、火花與雜訊少，壽命長；效率高、發熱少；同樣大小能轉得更快、出更大的力；搭配 FOC 驅動可以又安靜又平順。</td>'
  '<td>一定要配驅動器，系統比較貴、接線比較多；模型用 ESC 通常只能單向，起步與低速較弱；本身和有刷馬達一樣不能定位，要定位得加感測器與閉迴路控制。</td>'
  '<td>無人機與遙控模型、電腦與家電的風扇、電動滑板與電動車、硬碟與光碟機、雲台、機械手臂關節。</td></tr></tbody></table></div>')
a('  <div class="recap">')
a('    <h4>重點回顧</h4>')
a('    <ul>')
a('      <li>無刷馬達把線圈放在定子、磁鐵放在轉子，所以不需要碳刷與換向器。</li>')
a('      <li>換向從馬達裡面搬到外面的驅動器：每次兩相通電，六步輪一次，讓磁場永遠跑在轉子前面。</li>')
a('      <li>驅動器靠霍爾感測器或反電動勢知道轉子位置；沒有感測器的型號低速與起步較弱。</li>')
a('      <li>Arduino 只下命令：ESC 用舵機脈波、內建驅動器用 PWM 與方向腳位、FOC 驅動板用程式庫。</li>')
a('    </ul>')
a('  </div>')
a('  <div class="prose">')
a('    <p>無刷馬達的縱剖與橫剖圖、三相逆變器、電角度與 KV 值、FOC，以及三種控制方式的完整接線與程式，請見 <a href="dc-motor-b01.html#brushless">dc-motor-b01.html 的無刷馬達兩節</a>。</p>')
a('    <h3>本節名詞</h3>')
a('    <dl class="gloss">')
G = [
 ('無刷直流馬達（BLDC）', '線圈在定子、永久磁鐵在轉子，沒有碳刷與換向器的直流馬達，由外部驅動器換向。'),
 ('相（U、V、W）', '定子上的三組線圈。無刷馬達的 3 條動力線分別接到這三組線圈。'),
 ('內轉子、外轉子', '內轉子的磁鐵在中間轉；外轉子的磁鐵貼在外殼內側，整個外殼一起轉，無人機馬達多是這種。'),
 ('電子換向', '由驅動器依轉子的位置切換線圈電流，取代有刷馬達的換向器與碳刷。'),
 ('六步換相', '三相中每次讓兩相通電，六種組合依序輪一次，定子磁場就轉一圈。'),
 ('霍爾感測器', '偵測磁場的感測器。無刷馬達裡的三顆用來告訴驅動器轉子轉到哪裡，三個位元的組合對應六步。'),
 ('無感測器控制', '不用霍爾感測器，改量沒通電那一相的反電動勢來判斷轉子位置。轉子要先轉起來才量得到，所以起步較弱。'),
 ('三相逆變器', '驅動器裡的 6 個電子開關，每相一上一下，讓每一相可以接 +V、接 GND 或不接。'),
 ('ESC', '電子調速器（Electronic Speed Controller），模型用的無刷馬達驅動器。用和舵機相同的 50 Hz 脈波控制轉速。'),
 ('KV 值', '每伏特的無載轉速，單位 rpm/V。例如 1000 KV 的馬達接 11.1 V，無載約轉 11100 rpm。'),
 ('FOC', '磁場導向控制。驅動器依精確的轉子角度送出平滑的正弦電流，比六步換相安靜、平順，低速也能出力。'),
]
for dt, dd in G:
    a(f'      <dt>{dt}</dt><dd>{dd}</dd>')
a('    </dl>')
a('  </div>')
a('</section>')
a('')
sec = NL.join(L) + NL
anchor = '<section id="stepper">'
rep(anchor, sec + anchor)

# ---------- 開頭、導覽、總表 ----------
rep('<a href="#tt">TT 馬達</a><a href="#stepper">步進馬達</a>', '<a href="#tt">TT 馬達</a><a href="#bldc">無刷馬達</a><a href="#stepper">步進馬達</a>')
rep('  <h2>先看結論：五種馬達一張表</h2>', '  <h2>先看結論：六種馬達一張表</h2>')
rep('<b>這一節回答：</b>五種馬達最大的差別在哪？', '<b>這一節回答：</b>六種馬達最大的差別在哪？')
rep('<td>與直流馬達相同</td><td>不保證。轉速會隨負載改變</td><td>變慢</td></tr>' + NL,
    '<td>與直流馬達相同</td><td>不保證。轉速會隨負載改變</td><td>變慢</td></tr>' + NL +
    '      <tr><th scope="row">無刷直流馬達</th><td>沒有碳刷，要配驅動器才會轉</td><td>給驅動器的轉速命令（ESC 用脈波寬度）</td><td>一般不保證；用 FOC 閉迴路才能定速、定位</td><td>一般 ESC 變慢；閉迴路的加大出力</td></tr>' + NL)
rep('<p>這五種其實只有兩種基本原理。直流馬達、TT 馬達、RC 舵機是同一家：TT 馬達是直流馬達加齒輪，舵機是 TT 馬達再加上感測器與控制電路。步進馬達與工業伺服馬達是另一家：線圈固定在外圈，由外部的電子電路決定何時切換電流。</p>',
    '<p>這六種其實只有兩種基本原理。直流馬達、TT 馬達、RC 舵機是同一家：TT 馬達是直流馬達加齒輪，舵機是 TT 馬達再加上感測器與控制電路，換向都靠馬達裡的碳刷與換向器。無刷馬達、步進馬達與工業伺服馬達是另一家：線圈固定在外圈，由外部的電子電路決定何時切換電流。</p>')
rep('做 3D 列印機、滑台先讀<a href="#stepper">步進馬達</a>。', '做 3D 列印機、滑台先讀<a href="#stepper">步進馬達</a>；做無人機、螺旋槳或要長時間高速運轉，先讀<a href="#bldc">無刷直流馬達</a>。')
rep('兩者的構造與控制差異見<a href="dc-motor-b01.html#brushless">直流馬達專篇的「有刷與無刷」</a>。</p>',
    '它在本頁的<a href="#bldc">無刷直流馬達</a>一節，更完整的說明見<a href="dc-motor-b01.html#brushless">直流馬達專篇的無刷馬達兩節</a>。</p>')

# ---------- 放在一起比 ----------
rep('<b>這一節回答：</b>前面五節分開看，很難比較。這裡讓五種馬達同時面對同一個負載',
    '<b>這一節回答：</b>前面各節分開看，很難比較。這裡讓其中五種馬達同時面對同一個負載')
rep('<p>下面五種馬達各自收到一個固定的命令。',
    '<p>無刷馬達沒有放進來，因為它被拖住時的反應取決於驅動器：模型用 ESC 是開迴路，反應和直流馬達一樣是變慢；FOC 閉迴路驅動則像工業伺服，加大出力把轉速或位置補回來。</p>' + NL +
    '    <p>下面五種馬達各自收到一個固定的命令。')

# ---------- 構造與控制 ----------
rep('<b>這一節回答：</b>把五種馬達的構造、控制方式、性能並排成表', '<b>這一節回答：</b>把六種馬達的構造、控制方式、性能並排成表')
rep('<p>五種馬達在構造上的親屬關係如下。前三列一脈相承，每往下一列就多加一樣東西（銅色框）；後兩列的共同點是線圈在定子、由電子電路換向。</p>',
    '<p>六種馬達在構造上的親屬關係如下。前三列一脈相承，每往下一列就多加一樣東西（銅色框）；後三列的共同點是線圈在定子、磁鐵在轉子、由電子電路換向。</p>')
rep('    <div><b>步進馬達</b><span class="add">線圈在定子、磁鐵在轉子，無電刷，外部依序切換，不需回授</span></div>',
    '    <div><b>無刷直流馬達</b><span class="add">線圈在定子、磁鐵在轉子，無電刷，驅動器依轉子位置換相</span></div>' + NL +
    '    <div><b>步進馬達</b><span>線圈在定子、磁鐵在轉子，無電刷</span><span class="add">外部依序切換，不需回授</span></div>')
rep('<thead><tr><th></th><th>直流馬達</th><th>TT 馬達</th><th>步進馬達</th><th>RC 舵機</th><th>工業伺服</th></tr></thead>',
    '<thead><tr><th></th><th>直流馬達</th><th>TT 馬達</th><th>無刷馬達</th><th>步進馬達</th><th>RC 舵機</th><th>工業伺服</th></tr></thead>', 3)
rep('<div class="tbl"><table style="min-width:900px">', '<div class="tbl"><table style="min-width:1000px">', 3)
col3 = {
 '線圈位置': '定子', '換向方式': '驅動器（霍爾或反電動勢）', '減速機構': '無，可外加', '內建感測器': '霍爾感測器或無', '接線': '3 條動力線（＋5 條霍爾線）',
 '控制訊號': 'ESC 脈波或 PWM＋方向', '訊號代表': '轉速（油門）', '迴路型態': 'ESC 開迴路；FOC 可閉迴路', '驅動電路': 'ESC 或三相驅動器',
 '怎麼調速': '改脈波寬度或佔空比', '怎麼定位': '加編碼器＋FOC', 'Arduino 腳位': '數位×1（ESC）', 'Arduino 寫法': 'Servo.h／SimpleFOC',
 '連續旋轉': '可以', '典型轉速': '數千到數萬 rpm', '轉矩特性': '隨轉速線性下降，同尺寸比有刷大', '停止時保持位置': '不能（FOC 可以）',
 '定位精度': '無（FOC＋編碼器可達 0.1° 等級）', '過載時': '變慢；ESC 可能過熱保護', '相對價格': '中（含驅動器）',
}
d0 = s.index('<section id="design">'); d1 = s.index('</section>', d0)
ds = s[d0:d1]
for row, v in col3.items():
    m = re.search(r'(<tr><th scope="row">' + re.escape(row) + r'</th>(?:<td[^>]*>.*?</td>){2})', ds)
    assert m and ds.count('<tr><th scope="row">' + row + '</th>') == 1, row
    cls = ' class="m"' if row == 'Arduino 寫法' else ''
    ds = ds[:m.end()] + f'<td{cls}>{v}</td>' + ds[m.end():]
s = s[:d0] + ds + s[d1:]
rep('      <tr><th scope="row">步進馬達</th><td>線圈在外、磁鐵在內；定子磁極依相序輪流通電</td>',
    '      <tr><th scope="row">無刷馬達</th><td>線圈在外、磁鐵在內；兩相通電的合成磁場永遠超前轉子</td><td>本頁未畫；縱剖見<a href="dc-motor-b01.html#brushless">直流馬達專篇</a></td><td>只有轉子與轉軸；驅動器裡的開關依序切換</td></tr>' + NL +
    '      <tr><th scope="row">步進馬達</th><td>線圈在外、磁鐵在內；定子磁極依相序輪流通電</td>')

# ---------- 怎麼選 ----------
rep('高速、不需要太大力氣（風扇、螺旋槳）：直流馬達。低速、要推得動東西（車輪）：TT 馬達。</li>',
    '高速、不需要太大力氣（小風扇、玩具螺旋槳）：直流馬達。低速、要推得動東西（車輪）：TT 馬達。要大功率、長時間高速運轉（無人機、電動滑板）：無刷馬達配 ESC。</li>')
rep('<svg viewBox="0 0 760 300" role="img" aria-label="選馬達的流程圖：先問要一直轉還是定位，再依速度、力氣、範圍與負載選擇">',
    '<svg viewBox="0 0 760 300" role="img" aria-label="選馬達的流程圖：先問要一直轉還是定位，再依速度、力氣、範圍與負載選擇；高速又要大功率、長時間運轉時改用無刷馬達">')
rep('<text class="h" x="90" y="200" text-anchor="middle">直流馬達</text><text class="s" x="90" y="217" text-anchor="middle">風扇、螺旋槳</text>',
    '<text class="h" x="90" y="200" text-anchor="middle">直流馬達</text><text class="s" x="90" y="217" text-anchor="middle">小風扇、玩具螺旋槳</text>' + NL +
    '      <path class="wire" d="M90 224V250" marker-end="url(#b1f)"/>' + NL +
    '      <text class="s" x="98" y="242">要大功率、長時間運轉？</text>' + NL +
    '      <rect class="bxp" x="20" y="252" width="290" height="44" rx="4" style="stroke:var(--copper);stroke-width:2"/>' + NL +
    '      <text class="h" x="165" y="271" text-anchor="middle">無刷馬達＋ESC</text><text class="s" x="165" y="288" text-anchor="middle">無人機、電動滑板、散熱風扇</text>')
rep('停在銅色框就是建議的馬達。', '停在銅色框就是建議的馬達。走到直流馬達時，如果需要大功率或長時間高速運轉，沿箭頭往下改用無刷馬達。')

# ---------- 第二部分開場、名詞總表 ----------
rep('第一部分看的是五種馬達各自長什麼樣', '第一部分看的是六種馬達各自長什麼樣')
m = re.search(r'全頁共 (\d+) 個名詞', s); n0 = int(m.group(1))
rep(m.group(), f'全頁共 {n0 + len(G)} 個名詞')
idx = '    <div><h4>無刷直流馬達</h4>' + ''.join(f'<a href="#bldc">{dt}</a>' for dt, _ in G) + '</div>' + NL
rep('    <div><h4>步進馬達</h4>', idx + '    <div><h4>步進馬達</h4>')

# ---------- 實驗程式 ----------
assert s.endswith('</script>' + NL); s = s + script + NL
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok', n0, '->', n0 + len(G))
