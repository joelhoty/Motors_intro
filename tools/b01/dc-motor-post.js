// 把 dc-motor-b01.html 轉成 Markdown 的第二步：整理空行與粗體標點。用法見 dc-motor-conv.js。
const fs=require('fs');let s=fs.readFileSync(process.argv[2],'utf8');
s=s.split('\n').map(l=>/^\s+$/.test(l)?'':l).join('\n').replace(/\n{3,}/g,'\n\n');
const P=/[\s\p{P}\p{S}]/u;
s=s.split('\n').map(l=>{if(l.startsWith('|')||l.startsWith('```'))return l;const p=l.split('**');if(p.length<3||p.length%2===0)return l;
  for(let i=1;i<p.length;i+=2){const m=p[i].match(/[：，。；、]$/);if(m){p[i]=p[i].slice(0,-1);p[i+1]=m[0]+p[i+1];}
    else if(/[）」]$/.test(p[i])&&p[i+1]&&!P.test(p[i+1][0]))p[i+1]=' '+p[i+1];
    if(/^[（「]/.test(p[i])&&p[i-1]&&!P.test(p[i-1].slice(-1)))p[i-1]=p[i-1]+' ';}
  return p.join('**');}).join('\n');
s=s.replace(/b01 版：改寫自 dc-motor\.html，加強敘述、解釋與圖解。Markdown 版見 \[dc-motor-b01\.md\]\(dc-motor-b01\.md\)。/,
 '> 本文件是 [dc-motor-b01.html](dc-motor-b01.html) 的 Markdown 版，兩者內容相同（b01 版，改寫自 dc-motor.html 與 dc-motor.md，加強敘述、解釋與圖解）。\n> 文中的圖與四個互動實驗只以一行說明代替，請開啟 [dc-motor-b01.html](dc-motor-b01.html) 觀看與操作。\n> 五種馬達的總覽：[motor-types-b01.html](motor-types-b01.html)。');
// 文中的 (#id) 連結：在對應標題前放 <a id>，Markdown 裡也點得到
const anchors={'## 先認識：直流馬達的兩大類':'basics','## 有刷馬達與無刷馬達':'brushless','## 馬達特性與動態模擬':'dynamics','## 閉迴路控制：編碼器與 PID':'control','### 正反轉控制：原理、控制器與程式':'bldc-reverse','### 只有正負兩條線的「無刷馬達」：換向在哪裡做？':'bldc-2wire','### 無刷馬達：同樣的零件，位置對調':'bldc-parts'};
s=s.split('\n').map(l=>anchors[l.trim()]?`<a id="${anchors[l.trim()]}"></a>\n\n${l}`:l).join('\n');
for(const m of s.matchAll(/\]\(#([^)]+)\)/g))if(!s.includes(`<a id="${m[1]}">`))throw new Error('md 缺少錨點 #'+m[1]);
fs.writeFileSync(process.argv[3],s);
