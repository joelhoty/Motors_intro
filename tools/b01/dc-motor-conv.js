// 把 dc-motor-b01.html 轉成 Markdown（b01 版專用，互動實驗與圖以一行說明代替）。
// 用法：node tools/b01/dc-motor-conv.js dc-motor-b01.html 暫存.md
//       node tools/b01/dc-motor-post.js 暫存.md dc-motor-b01.md
const fs=require('fs');
const html=fs.readFileSync(process.argv[2],'utf8');const base='dc-motor-b01.html';
const ent=s=>s.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&');
const inline=x=>ent(x.replace(/<br\s*\/?>/g,' / ').replace(/<code>([\s\S]*?)<\/code>/g,'`$1`')
  .replace(/<a href="([^"]*)">([\s\S]*?)<\/a>/g,'[$2]($1)').replace(/<\/?(b|strong)\b[^>]*>/g,'**')
  .replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim());
function table(body){const rows=[];for(const r of body.matchAll(/<tr>([\s\S]*?)<\/tr>/g)){
  const cells=[...r[1].matchAll(/<t[hd]([^>]*)>([\s\S]*?)<\/t[hd]>/g)].map(c=>{let t=inline(c[2]).replace(/\|/g,'\|');if(/class="m"/.test(c[1])&&/^[A-Za-z][\w.]*$|^[A-Za-z][^、]*\(/.test(t))t='`'+t+'`';return t||' ';});rows.push(cells);}
  return '\n\n| '+rows[0].join(' | ')+' |\n|'+rows[0].map(()=>'---').join('|')+'|\n'+rows.slice(1).map(r=>'| '+r.join(' | ')+' |').join('\n')+'\n\n';}
function blocks(s,open,fn){for(let k;(k=s.indexOf(open))>=0;){const re=/<div\b|<\/div>/g;re.lastIndex=k;let d=0,end=s.length,m;
  while((m=re.exec(s))){d+=m[0]==='</div>'?-1:1;if(d===0){end=re.lastIndex;break;}}s=s.slice(0,k)+fn(s.slice(k,end))+s.slice(end);}return s;}
let s=html.slice(html.indexOf('<div class="wrap">'));
s=s.replace(/<script[\s\S]*?<\/script>/g,'').replace(/<nav[\s\S]*?<\/nav>/g,'').replace(/<!--[\s\S]*?-->/g,'').replace(/<div class="eyebrow">[\s\S]*?<\/div>/g,'');
const codes=[];
s=s.replace(/<pre class="code"[^>]*>([\s\S]*?)<\/pre>/g,(_,c)=>{codes.push('```cpp\n'+ent(c.replace(/<[^>]+>/g,''))+'\n```');return `\n\n@@CODE${codes.length-1}@@\n\n`;});
s=s.replace(/<div class="eq">([\s\S]*?)<\/div>/g,(_,c)=>{codes.push('```\n'+ent(c.replace(/<[^>]+>/g,''))+'\n```');return `\n\n@@CODE${codes.length-1}@@\n\n`;});
s=blocks(s,'<div class="bench">',b=>{const t=inline((b.match(/<h3>([\s\S]*?)<\/h3>/)||[,''])[1]);const how=(b.match(/<p class="how">([\s\S]*?)<\/p>/)||[,''])[1];
  return `\n\n> **互動實驗：${t}**。這是可以操作的模擬，請開啟 [${base}](${base}) 使用。${how?inline(how).replace(/^\*\*怎麼看這張圖：\*\*/,'畫面說明：'):''}\n\n`;});
s=blocks(s,'<div class="fig',b=>{const label=(b.match(/aria-label="([^"]*)"/)||[,'圖'])[1];const how=(b.match(/<p class="how">([\s\S]*?)<\/p>/)||[,''])[1];
  return `\n\n> **圖**：${label}。請開啟 [${base}](${base}) 觀看。\n>\n> ${inline(how)}\n\n`;});
s=s.replace(/<div class="(recap|myth)">\s*<h4>([\s\S]*?)<\/h4>\s*<ul>([\s\S]*?)<\/ul>\s*<\/div>/g,(_,c,h,b)=>`\n\n> **${inline(h)}**\n>\n`+[...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(x=>`> - ${inline(x[1])}`).join('\n')+'\n\n');
s=s.replace(/<p class="key">([\s\S]*?)<\/p>/g,(_,b)=>'\n\n> **重點**：'+inline(b)+'\n\n');
s=s.replace(/<div class="warn">([\s\S]*?)<\/div>/g,(_,b)=>'\n\n> **注意**：'+inline(b)+'\n\n');
s=s.replace(/<table[^>]*>([\s\S]*?)<\/table>/g,(_,b)=>table(b));
s=s.replace(/<p class="q">([\s\S]*?)<\/p>/g,(_,b)=>'\n\n> '+inline(b)+'\n\n');
s=s.replace(/<ol>([\s\S]*?)<\/ol>/g,(_,b)=>'\n\n'+[...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map((x,n)=>`${n+1}. ${inline(x[1])}`).join('\n')+'\n\n');
s=s.replace(/<ul>([\s\S]*?)<\/ul>/g,(_,b)=>'\n\n'+[...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(x=>`- ${inline(x[1])}`).join('\n')+'\n\n');
// 頁內錨點：<section id> 與 <h3 id> 在 Markdown 裡換成 <a id>，文中的 (#id) 連結才點得到
s=s.replace(/<section id="([^"]+)">\s*<h2>([\s\S]*?)<\/h2>/g,(_,id,b)=>`\n\n---\n\n@@AID:${id}@@\n\n## ${inline(b)}\n\n`);
s=s.replace(/<h3 id="([^"]+)">([\s\S]*?)<\/h3>/g,(_,id,b)=>`\n\n@@AID:${id}@@\n\n### ${inline(b)}\n\n`);
s=s.replace(/<h1>([\s\S]*?)<\/h1>/g,(_,b)=>`\n\n# ${inline(b)}\n\n`).replace(/<h2>([\s\S]*?)<\/h2>/g,(_,b)=>`\n\n---\n\n## ${inline(b)}\n\n`).replace(/<h3[^>]*>([\s\S]*?)<\/h3>/g,(_,b)=>`\n\n### ${inline(b)}\n\n`);
s=s.replace(/<footer>([\s\S]*?)<\/footer>/g,(_,b)=>'\n\n---\n\n'+[...b.matchAll(/<p>([\s\S]*?)<\/p>/g)].map(x=>`*${inline(x[1])}*`).join('\n\n')+'\n\n');
s=s.replace(/<p[^>]*>([\s\S]*?)<\/p>/g,(_,b)=>`\n\n${inline(b)}\n\n`);
s=s.replace(/<[^>]+>/g,'');
s=s.replace(/@@AID:([^@]+)@@/g,(_,id)=>`<a id="${id}"></a>`);
s=s.split('\n').map(l=>l.replace(/^[ \t]+(?=\S)/,'')).join('\n');
s=s.replace(/@@CODE(\d+)@@/g,(_,i)=>codes[+i]);
s=s.replace(/\n{3,}/g,'\n\n').trim()+'\n';
fs.writeFileSync(process.argv[3],s);
