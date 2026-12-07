# 在 dc-motor-b01.html「拆開來看：零件與位置」補上無刷馬達：標明第一張圖是有刷，
# 接著加一張同樣畫法、同樣比例的無刷馬達縱剖簡圖與有刷／無刷零件對照表。
# 用法：python -I tools/b01/dc-bldc-parts-gen.py dc-motor-b01.html，再重新產生 dc-motor-b01.md
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
NL = '\r\n'
assert 'id="bldc-parts"' not in s, '已經加過：先 git checkout dc-motor-b01.html 再執行'

def rep(o, n):
    global s
    assert s.count(o) == 1, o
    s = s.replace(o, n)

rep('<p>先看實物。小型直流馬達（例如常見的 130 型）外面是一個金屬罐，一端伸出轉軸，另一端是塑膠後蓋，後蓋上有兩個焊接端子。下圖把它沿著轉軸剖開。</p>',
    '<p>直流馬達分成有刷與無刷兩類（見<a href="#basics">兩大類</a>），兩者裡面的零件很像，但擺放的位置不一樣。先看<b>有刷馬達</b>：小型有刷直流馬達（例如常見的 130 型）外面是一個金屬罐，一端伸出轉軸，另一端是塑膠後蓋，後蓋上有兩個焊接端子。下圖把它沿著轉軸剖開。看完再對照<a href="#bldc-parts">無刷馬達</a>。</p>')
rep('aria-label="小型直流馬達沿轉軸剖開的側視圖，標出機殼、磁鐵、電樞鐵芯、線圈、換向器、電刷、轉軸、軸承與端子"',
    'aria-label="有刷直流馬達沿轉軸剖開的側視圖，標出機殼、磁鐵、電樞鐵芯、線圈、換向器、電刷、轉軸、軸承與端子"')

U, VV, W = '#d6b21f', '#2f9e5b', '#2f6fb5'
svg = f'''    <div class="sv"><svg viewBox="0 0 760 310" style="min-width:620px" role="img" aria-label="內轉子型無刷直流馬達沿轉軸剖開的側視圖，和上圖同方向同比例：外殼內側固定著矽鋼片定子鐵芯與三相線圈，轉子是貼著 N、S 磁鐵的鐵芯，後端是霍爾感測器電路板，引出 3 條相線與 5 條霍爾訊號線；沒有換向器與電刷">
      <!-- 轉軸 -->
      <rect x="24" y="144" width="476" height="12" class="ft"/>
      <!-- 外殼 -->
      <rect x="120" y="60" width="360" height="180" rx="10" style="fill:none;stroke:var(--muted);stroke-width:8"/>
      <!-- 定子鐵芯（固定在外殼內側） -->
      <rect x="180" y="66" width="240" height="40" class="ft"/>
      <rect x="180" y="194" width="240" height="40" class="ft"/>
      <path class="gr" d="M204 66V106M228 66V106M252 66V106M276 66V106M300 66V106M324 66V106M348 66V106M372 66V106M396 66V106M204 194V234M228 194V234M252 194V234M276 194V234M300 194V234M324 194V234M348 194V234M372 194V234M396 194V234" style="stroke:var(--panel);stroke-opacity:.6"/>
      <!-- 定子線圈：鐵芯兩端凸出的線圈端部 -->
      <rect x="162" y="70" width="18" height="34" class="fc"/><rect x="420" y="70" width="18" height="34" class="fc"/>
      <rect x="162" y="196" width="18" height="34" class="fc"/><rect x="420" y="196" width="18" height="34" class="fc"/>
      <!-- 轉子：鐵芯＋表面磁鐵 -->
      <rect x="200" y="122" width="200" height="56" class="ft"/>
      <rect x="200" y="110" width="200" height="12" class="fn"/><text x="300" y="120" text-anchor="middle" class="b tw" style="font-size:10px">N</text>
      <rect x="200" y="178" width="200" height="12" class="fs"/><text x="300" y="188" text-anchor="middle" class="b tw" style="font-size:10px">S</text>
      <text x="300" y="140" text-anchor="middle" class="b">轉子</text>
      <!-- 霍爾感測器電路板 -->
      <rect x="448" y="92" width="10" height="116" style="fill:var(--good)"/>
      <rect x="438" y="112" width="10" height="10" class="fk"/><rect x="438" y="178" width="10" height="10" class="fk"/>
      <!-- 軸承 -->
      <rect x="110" y="136" width="20" height="28" class="bx"/>
      <rect x="466" y="136" width="20" height="28" class="bx"/>
      <!-- 三相線（粗）與霍爾訊號線（細） -->
      <path d="M438 78C470 78 480 70 520 70H600" style="fill:none;stroke:{U};stroke-width:4"/>
      <path d="M438 88C470 88 484 86 520 86H600" style="fill:none;stroke:{VV};stroke-width:4"/>
      <path d="M438 98C466 98 486 102 520 102H600" style="fill:none;stroke:{W};stroke-width:4"/>
      <path d="M458 196C490 196 500 200 520 200H600M458 200C490 200 500 208 520 208H600M458 204C490 204 500 216 520 216H600M458 208C490 208 500 224 520 224H600M458 212C490 212 500 232 520 232H600" style="fill:none;stroke:var(--muted);stroke-width:1.5"/>
      <text x="608" y="74" class="b" style="font-size:11px">U</text><text x="608" y="90" class="b" style="font-size:11px">V</text><text x="608" y="106" class="b" style="font-size:11px">W</text>
      <text x="630" y="90">3 條相線</text>
      <text x="608" y="220">5 條霍爾訊號線</text><text x="608" y="238" class="s">（5V、GND、H1–H3）</text>
      <!-- 上方標註 -->
      <text x="110" y="34" text-anchor="middle">外殼（常用鋁）</text><path class="km" d="M120 40L132 60"/>
      <text x="270" y="34" text-anchor="middle">定子鐵芯（不動）</text><path class="km" d="M270 40V66"/>
      <text x="420" y="34" text-anchor="middle">定子線圈（三相）</text><path class="km" d="M424 40L430 70"/>
      <text x="560" y="34" text-anchor="middle">霍爾感測器</text><path class="km" d="M548 40L452 92"/>
      <!-- 下方標註 -->
      <text x="60" y="292" text-anchor="middle">轉軸</text><path class="km" d="M60 276V158"/>
      <text x="150" y="292" text-anchor="middle">軸承</text><path class="km" d="M146 276L122 166"/>
      <text x="300" y="292" text-anchor="middle">轉子磁鐵（會轉）</text><path class="km" d="M300 276V190"/><circle cx="300" cy="190" r="2.5" style="fill:var(--ink)"/>
      <text x="476" y="276" text-anchor="middle" class="s">後端：沒有換向器、</text><text x="476" y="292" text-anchor="middle" class="s">沒有碳刷</text>
      <text x="24" y="128" class="s">出力軸端</text>
    </svg></div>'''
how = ('    <p class="how"><b>怎麼看這張圖：</b>和上面的有刷馬達對照著看。會轉的轉子上只有磁鐵（上 N、下 S），沒有線圈；'
       '線圈改繞在外圈不動的定子鐵芯上，所以電線可以直接從線圈拉出來，不需要碳刷滑動送電。後端原本放換向器和碳刷的位置，'
       '換成一片霍爾感測器電路板，負責告訴驅動器「轉子現在轉到哪裡」。磁鐵在上圖是定子、在這張圖是轉子，位置對調了。</p>')
tbl = '''  <div class="tbl"><table>
    <thead><tr><th>對照</th><th>有刷（上一張圖）</th><th>無刷（這張圖）</th></tr></thead>
    <tbody>
      <tr><td>會轉的部分</td><td>電樞：鐵芯＋線圈</td><td>轉子：鐵芯＋磁鐵</td></tr>
      <tr><td>不動的部分</td><td>磁鐵＋鋼製機殼</td><td>定子：矽鋼片鐵芯＋三相線圈</td></tr>
      <tr><td>誰來換向</td><td>換向器＋碳刷（機械式，馬達自己做）</td><td>外接驅動器（電子式）；霍爾感測器告訴它轉子的位置，沒有感測器的型號改用反電動勢判斷</td></tr>
      <tr><td>對外的線</td><td>2 條，接上電池就轉</td><td>3 條相線 U、V、W（有感測器時另有 5 條細線），一定要接驅動器</td></tr>
      <tr><td>會磨耗的零件</td><td>碳刷、換向器、軸承</td><td>只有軸承</td></tr>
      <tr><td>外殼</td><td>鋼，同時是磁路的一部分</td><td>常用鋁；磁力線改走定子鐵芯的外圈（軛部）</td></tr>
    </tbody></table></div>'''
block = (NL + '  <div class="prose">' + NL +
         '    <h3 id="bldc-parts">無刷馬達：同樣的零件，位置對調</h3>' + NL +
         '    <p>無刷直流馬達（BLDC）裡面一樣有磁鐵、矽鋼片鐵芯和銅線圈，差別在擺放位置：<b>線圈固定在外圈不動，磁鐵裝在轉子上</b>，'
         '後端也沒有換向器和碳刷。下圖是最常見的內轉子型（電腦風扇、無人機用的是磁鐵在外圈轉動的外轉子型），畫法、方向和比例都和上圖相同。</p>' + NL +
         '  </div>' + NL + NL +
         '  <div class="fig">' + NL + svg + NL + how + NL + '  </div>' + NL + NL + tbl + NL + NL +
         '  <div class="prose">' + NL +
         '    <p>無刷馬達的擬真剖面、外轉子型的樣子，以及驅動器怎麼代替換向器，見<a href="#brushless">有刷馬達與無刷馬達</a>一節。'
         '接下來這一節的定子、轉子、換向器與電刷，講的都是<b>有刷馬達</b>的原理。</p>' + NL +
         '  </div>' + NL)
anchor = '    <h3>定子：固定的磁場</h3>'
k = s.index(anchor)
pstart = s.rindex('  <div class="prose">', 0, k)  # 渦電流段落所在的 prose 區塊
# 把 prose 區塊切開：渦電流段落留在前面，插入無刷對照，再接定子
head = s[:k].rstrip() + NL + '  </div>' + NL
s = head + block + NL + '  <div class="prose">' + NL + s[k:]
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
