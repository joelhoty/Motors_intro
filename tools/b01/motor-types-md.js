// 把 motor-types-b01.html（互動頁）轉成 Markdown。改寫自 tools/html2md.js，另外處理實驗面板、操作清單、回顧框等。
// 用法：node md.js b01.html 原版.md 輸出.md
const fs = require('fs');
const [, , src, origMd, out] = process.argv;
const html = fs.readFileSync(src, 'utf8');
const base = 'motor-types-b01.html';
const ent = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&');
const inline = x => ent(x.replace(/<br\s*\/?>/g, ' / ').replace(/<sup>([\s\S]*?)<\/sup>/g, '^$1').replace(/<code>([\s\S]*?)<\/code>/g, '`$1`')
  .replace(/<a href="([^"]*)">([\s\S]*?)<\/a>/g, '[$2]($1)').replace(/<\/?(b|strong)\b[^>]*>/g, '**')
  .replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim()).replace(/\*\*\*\*/g, '').split('**').map((p, i, a) => { if (i % 2 && i < a.length - 1) { const m = p.match(/[：。，、」）]+$/); if (m) { a[i + 1] = m[0] + a[i + 1]; return p.slice(0, -m[0].length); } } return p; }).join('**');

function table(body) {
  const rows = [];
  for (const r of body.matchAll(/<tr>([\s\S]*?)<\/tr>/g)) rows.push([...r[1].matchAll(/<t[hd][^>]*>([\s\S]*?)<\/t[hd]>/g)].map(c => inline(c[1]).replace(/\|/g, '\\|') || ' '));
  if (!rows.length) return '';
  const n = Math.max(...rows.map(r => r.length)); rows.forEach(r => { while (r.length < n) r.push(' '); });
  return '\n\n| ' + rows[0].join(' | ') + ' |\n|' + rows[0].map(() => '---').join('|') + '|\n' + rows.slice(1).map(r => '| ' + r.join(' | ') + ' |').join('\n') + '\n\n';
}
// 找出以 k 開頭的 <div ...> 的完整範圍
function blockEnd(s, k) { const re = /<div\b|<\/div>/g; re.lastIndex = k; let d = 0, m; while ((m = re.exec(s))) { d += m[0] === '</div>' ? -1 : 1; if (d === 0) return re.lastIndex; } return s.length; }
function eachBlock(s, start, fn) { for (let k; (k = s.indexOf(start)) >= 0;) { const e = blockEnd(s, k); s = s.slice(0, k) + fn(s.slice(k, e)) + s.slice(e); } return s; }

// Arduino 範例程式從 script 取出
const ard = {}; for (const m of html.matchAll(/^  (\w+):`([\s\S]*?)`/gm)) ard[m[1]] = m[2];
const tabs = [...html.matchAll(/<button data-k="(\w+)"[^>]*>([\s\S]*?)<\/button>/g)].map(m => [m[1], m[2]]);

let s = html.slice(html.indexOf('<div class="wrap">'), html.indexOf('<script>'));
s = s.replace(/<nav[\s\S]*?<\/nav>/g, '').replace(/<!--[\s\S]*?-->/g, '').replace(/<div class="eyebrow">[\s\S]*?<\/div>/g, '');
const codes = []; const keep = c => { codes.push(c); return `\n\n@@CODE${codes.length - 1}@@\n\n`; };
s = s.replace(/<pre class="code">([\s\S]*?)<\/pre>/g, (_, c) => keep('```cpp\n' + ent(c.replace(/<[^>]+>/g, '')) + '\n```'));
s = s.replace(/<div class="(eq|ex)">([\s\S]*?)<\/div>/g, (_, k, c) => keep('```text\n' + ent(c.replace(/<[^>]+>/g, '')) + '\n```'));
// 實驗面板 → 摘要
s = eachBlock(s, '<div class="bench">', b => {
  const t = b.match(/<div class="bench-title"><h3>([\s\S]*?)<\/h3><span>([\s\S]*?)<\/span>/);
  const L = [`> **互動實驗：${inline(t[1])}**（${inline(t[2])}）`];
  const how = b.match(/<p class="how"[^>]*>([\s\S]*?)<\/p>/); if (how) L.push('> - ' + inline(how[1]));
  const views = [...b.matchAll(/<div class="view-h"><b>([\s\S]*?)<\/b>/g)].map(m => inline(m[1])); if (views.length) L.push('> - 動態視圖：' + views.join('、'));
  const cards = [...b.matchAll(/<h4>([\s\S]*?)<\/h4><div class="cmd">([\s\S]*?)<\/div>/g)].map(m => `${inline(m[1])}（${inline(m[2])}）`); if (cards.length) L.push('> - 同場比較：' + cards.join('；'));
  const ctl = [...b.matchAll(/<label[^>]*>([\s\S]*?)<\/label>/g)].map(m => inline(m[1])).concat([...b.matchAll(/<div class="ctl-h"><span>([\s\S]*?)<\/span>/g)].map(m => inline(m[1])));
  if (ctl.length) L.push('> - 可調整：' + ctl.join('、'));
  const rd = [...b.matchAll(/<dt>([\s\S]*?)<\/dt>/g)].map(m => inline(m[1])); if (rd.length) L.push('> - 即時讀數：' + rd.join('、'));
  L.push(`> - 操作方式：用瀏覽器開啟 [${base}](${base})`);
  let o = '\n\n' + L.join('\n') + '\n\n';
  if (b.includes('id="ard-code"')) o += '@@ARD@@';
  return o;
});
s = eachBlock(s, '<div class="fig">', b => {
  const label = (b.match(/aria-label="([^"]*)"/) || [, '圖'])[1];
  const cap = (b.match(/<p class="cap">([\s\S]*?)<\/p>/) || [, ''])[1];
  return `\n\n> **圖**：${label}。請開啟 [${base}](${base}) 觀看。\n>\n> ${inline(cap)}\n\n`;
});
s = s.replace(/<div class="bd"><svg[^>]*aria-label="([^"]*)"[\s\S]*?<\/svg><\/div>/g, (_, l) => `\n\n> **圖**：${l}。請開啟 [${base}](${base}) 觀看。\n\n`);
s = s.replace(/<div class="(recap|myth)">\s*<h4>([\s\S]*?)<\/h4>\s*<ul>([\s\S]*?)<\/ul>\s*<\/div>/g, (_, k, h, b) =>
  `\n\n> **${inline(h)}**\n>\n` + [...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(x => '> - ' + inline(x[1])).join('\n') + '\n\n');
s = s.replace(/<div class="chain">([\s\S]*?)\n  <\/div>/g, (_, b) => '\n\n' + [...b.matchAll(/<div><b>([\s\S]*?)<\/b>([\s\S]*?)<\/div>/g)].map(x => `- **${inline(x[1])}**：${[...x[2].matchAll(/<span[^>]*>([\s\S]*?)<\/span>/g)].map(y => inline(y[1])).join(' ')}`).join('\n') + '\n\n');
s = s.replace(/<div class="idx">([\s\S]*?)\n  <\/div>/g, (_, b) => '\n\n' + [...b.matchAll(/<div><h4>([\s\S]*?)<\/h4>([\s\S]*?)<\/div>/g)].map(x => `- **${inline(x[1])}**：${[...x[2].matchAll(/<a [^>]*>([\s\S]*?)<\/a>/g)].map(y => inline(y[1])).join('、')}`).join('\n') + '\n\n');
s = s.replace(/<ul class="try">([\s\S]*?)<\/ul>/g, (_, b) => '\n\n' + [...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(x => {
  const p = x[1].split(/<br\s*\/?>/).map(y => y.replace(/<b>([\s\S]*?)<\/b>/, '$1@@'));
  return p.map((y, i) => { const [h, t] = y.split('@@'); return i === 0 ? `- **${inline(h)}**：${inline(t)}` : `  - ${inline(h)}：${inline(t)}`; }).join('\n');
}).join('\n') + '\n\n');
s = s.replace(/<table[^>]*>([\s\S]*?)<\/table>/g, (_, b) => table(b));
s = s.replace(/<dl class="gloss">([\s\S]*?)<\/dl>/g, (_, b) => '\n\n' + [...b.matchAll(/<dt>([\s\S]*?)<\/dt><dd>([\s\S]*?)<\/dd>/g)].map(x => `- **${inline(x[1])}**：${inline(x[2])}`).join('\n') + '\n\n');
s = s.replace(/<p class="key">([\s\S]*?)<\/p>/g, (_, b) => '\n\n> **重點**：' + inline(b) + '\n\n');
s = s.replace(/<p class="how"[^>]*>([\s\S]*?)<\/p>/g, (_, b) => '\n\n> ' + inline(b) + '\n\n');
s = s.replace(/<p class="cap">([\s\S]*?)<\/p>/g, (_, b) => '\n\n*' + inline(b) + '*\n\n');
s = s.replace(/<ol>([\s\S]*?)<\/ol>/g, (_, b) => '\n\n' + [...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map((x, n) => `${n + 1}. ${inline(x[1])}`).join('\n') + '\n\n');
s = s.replace(/<ul>([\s\S]*?)<\/ul>/g, (_, b) => '\n\n' + [...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(x => `- ${inline(x[1])}`).join('\n') + '\n\n');
s = s.replace(/<h1>([\s\S]*?)<\/h1>/g, (_, b) => `\n\n# ${inline(b)}\n\n> 本文件與互動頁面 [${base}](${base}) 內容相同，章節一一對應（b01 版，改寫自 motor-types.html／motor-types.md）。文中標示「互動實驗」與「圖」的地方，在頁面上是可以操作的動態模擬或示意圖。\n\n`)
  .replace(/<h2>([\s\S]*?)<\/h2>/g, (_, b) => `\n\n---\n\n## ${inline(b)}\n\n`).replace(/<h3[^>]*>([\s\S]*?)<\/h3>/g, (_, b) => `\n\n### ${inline(b)}\n\n`);
s = s.replace(/<p[^>]*>([\s\S]*?)<\/p>/g, (_, b) => { const t = inline(b); return t ? `\n\n${t}\n\n` : ''; }).replace(/<footer>([\s\S]*?)<\/footer>/g, (_, b) => `\n\n---\n\n*${inline(b)}*\n\n`);
s = s.replace(/<[^>]+>/g, '');
s = s.split('\n').map(l => { l = l.replace(/\s+$/, ''); return /^\s+(-|\d+\.)\s/.test(l) ? l : l.replace(/^ +/, ''); }).join('\n').replace(/\n{3,}/g, '\n\n').trim();
// Arduino 範例：放在該節說明之後、名詞總表之前
const ardMd = tabs.map(([k, t], i) => `### 範例 ${i + 1}：${inline(t).replace('：', '，')}\n\n\`\`\`cpp\n${ard[k]}\n\`\`\``).join('\n\n');
s = s.replace('@@ARD@@', '');
s = s.replace(/\n\n---\n\n## 名詞總表/, '\n\n' + ardMd + '\n\n---\n\n## 名詞總表');
s = s.replace(/@@CODE(\d+)@@/g, (_, i) => codes[+i].replace(/\s+\n```$/, '\n```'));
// 附錄：沿用原版 md 的附錄，連結改指 b01
const o = fs.readFileSync(origMd, 'utf8').replace(/\r\n/g, '\n');
let app = o.slice(o.indexOf('## 附錄'));
const map = { 'dc-motor.html': 'dc-motor-b01.html', 'tt-motor.html': 'tt-motor-b01.html', 'mg996r-servo.html': 'mg996r-servo-b01.html', 'motor-controllers.html': 'motor-controllers-b01.html', 'motor-types.html': 'motor-types-b01.html' };
app = app.replace(/\b(dc-motor|tt-motor|mg996r-servo|motor-controllers|motor-types)\.html/g, m => map[m]);
s += '\n\n---\n\n' + app.trim(); s = s.replace(/\n{3,}/g, '\n\n');
fs.writeFileSync(out, s.replace(/\n/g, '\r\n') + '\r\n');
console.log(out, s.split('\n').length, '行', codes.length, '段');
