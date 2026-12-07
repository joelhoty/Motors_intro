# 在 tt-motor-b01.html 材料清單後加「收到馬達先確認：TT 馬達是有刷馬達」，排錯表加一列。
# 用法：python -I tools/b01/tt-brushed-check-gen.py tt-motor-b01.html，再 node tools/html2md.js tt-motor-b01.html
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
NL = '\r\n'
assert 'id="brushed-check"' not in s, '已經加過：先 git checkout tt-motor-b01.html 再執行'

def rep(o, n):
    global s
    assert s.count(o) == 1, o
    s = s.replace(o, n)

block = NL.join([
 '  <div class="prose">',
 '    <h3 id="brushed-check">收到馬達先確認：TT 馬達是有刷馬達</h3>',
 '    <p>TT 馬達的黃色齒輪箱裡裝的是一顆 130 型<b>有刷直流馬達</b>，兩條線就是接到馬達裡的兩塊碳刷，換向由碳刷和換向器自己完成（原理見<a href="dc-motor-b01.html#structure">直流馬達：結構與原理</a>）。'
 '這一頁的接法和程式都假設它是有刷馬達：對調兩條線就反轉，L298N 才能控制方向。</p>',
 '    <p>市面上也有外觀很像、同樣只有兩條線的「直流無刷」減速馬達，它把驅動電路做在馬達裡面，接反不會反轉，也不能用 L298N 控制方向'
 '（見<a href="dc-motor-b01.html#bldc-2wire">只有兩條線的無刷馬達</a>）。收到馬達時可以用下面的方法確認，前兩個不用通電：</p>',
 '    <ol>',
 '      <li><b>短路兩條線，用手轉輪子</b>：先讓兩條線分開，用手轉輪子感覺一下阻力；再把兩條線碰在一起，轉同樣的速度。'
 '有刷馬達會明顯變重，因為馬達被轉動時會發電，兩條線短路就形成電流，產生煞車的力。齒輪箱讓馬達轉得比輪子快 48 倍，所以差別很明顯。內建驅動器的無刷馬達手感幾乎不變。</li>',
 '      <li><b>用三用電表量兩條線之間的電阻</b>：有刷馬達量到幾 Ω 到十幾 Ω（數值依型號而定），一邊量一邊慢慢轉輪子，讀值會小幅跳動，那是碳刷換到不同的換向片。'
 '內建驅動器的無刷馬達量不到穩定的低電阻，紅黑表筆對調後讀值也不一樣。</li>',
 '      <li><b>通電測轉向</b>：前兩項確認是有刷之後，用兩顆 AA 電池（3 V）短暫接上，看輪子往哪轉，再把兩條線對調。會反轉就是有刷馬達。'
 '如果前兩項的結果像無刷馬達，就不要做這一項：接反可能燒掉它的驅動電路。</li>',
 '    </ol>',
 '    <p>這三項也可以順便檢查馬達有沒有壞：短路時一點都不變重、電表量到無限大（開路）或接近 0 Ω（短路），都表示馬達或它的線有問題。</p>',
 '  </div>',
 ''])
anchor = '  <div class="prose"><h3>程式 5 才需要的材料</h3></div>'
rep(anchor, block + anchor)

row = ('      <tr><th scope="row">對調馬達的兩條線，轉向不會改變</th><td>這顆可能不是有刷馬達，而是內建驅動器的兩線無刷馬達</td>'
       '<td>照<a href="#brushed-check">收到馬達先確認</a>的方法檢查。是無刷的話，L298N 只能控制它開關與速度，不能讓它反轉；換一顆有刷的 TT 馬達</td></tr>')
after = '      <tr><th scope="row">方向和預期相反</th>'
k = s.index(after); e = s.index('</tr>', k) + len('</tr>')
s = s[:e] + NL + row + s[e:]
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
