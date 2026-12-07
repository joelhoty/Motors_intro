// 把實作教學頁（tt-motor.html、mg996r-servo.html 這類靜態講義）轉成 Markdown。
// 用法：node tools/html2md.js tt-motor.html            → 產生 tt-motor.md
//       node tools/html2md.js a.html b.html             → 一次轉多個
// 支援：標題、段落、重點框、警告框、清單、表格（含 rowspan/colspan）、名詞表、程式碼區塊。
// SVG 圖會換成一行說明，請讀者開啟 HTML 頁面看圖。
const fs = require('fs');
const path = require('path');

const ent = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&');
const inline = x => ent(x.replace(/<br\s*\/?>/g, ' / ').replace(/<code>([\s\S]*?)<\/code>/g, '`$1`')
  .replace(/<a href="([^"]*)">([\s\S]*?)<\/a>/g, '[$2]($1)').replace(/<\/?(b|strong)\b[^>]*>/g, '**')
  .replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim());

function table(body) {
  const rows = []; const carry = {};
  for (const r of body.matchAll(/<tr>([\s\S]*?)<\/tr>/g)) {
    const cells = [...r[1].matchAll(/<t[hd]([^>]*)>([\s\S]*?)<\/t[hd]>/g)];
    const out = []; let ci = 0;
    const fill = () => { while (carry[out.length]) { const c = carry[out.length]; out.push(c.text); if (--c.left === 0) delete carry[out.length - 1]; } };
    fill();
    for (const c of cells) {
      const text = inline(c[2]).replace(/\|/g, '\\|') || ' ';
      const rs = +(c[1].match(/rowspan="(\d+)"/) || [0, 1])[1], cs = +(c[1].match(/colspan="(\d+)"/) || [0, 1])[1];
      for (let k = 0; k < cs; k++) { if (rs > 1) carry[out.length] = { text, left: rs - 1 }; out.push(text); fill(); }
      ci++;
    }
    rows.push(out);
  }
  if (!rows.length) return '';
  const n = Math.max(...rows.map(r => r.length)); rows.forEach(r => { while (r.length < n) r.push(' '); });
  return '\n\n| ' + rows[0].join(' | ') + ' |\n|' + rows[0].map(() => '---').join('|') + '|\n' + rows.slice(1).map(r => '| ' + r.join(' | ') + ' |').join('\n') + '\n\n';
}

function convert(file) {
  const html = fs.readFileSync(file, 'utf8');
  const base = path.basename(file);
  let s = html.slice(html.indexOf('<div class="wrap">'));
  s = s.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<nav[\s\S]*?<\/nav>/g, '').replace(/<!--[\s\S]*?-->/g, '').replace(/<div class="eyebrow">[\s\S]*?<\/div>/g, '');
  // 程式碼先抽出來，避免被後面的規則動到
  const codes = [];
  s = s.replace(/<pre class="code"[^>]*>([\s\S]*?)<\/pre>/g, (_, c) => { codes.push(ent(c.replace(/<[^>]+>/g, ''))); return `\n\n@@CODE${codes.length - 1}@@\n\n`; });
  // 圖：找出每個 <div class="fig ..."> 的完整範圍（div 可能巢狀），換成一行說明
  for (let k; (k = s.indexOf('<div class="fig')) >= 0;) {
    const re = /<div\b|<\/div>/g; re.lastIndex = k; let depth = 0, end = s.length, m;
    while ((m = re.exec(s))) { depth += m[0] === '</div>' ? -1 : 1; if (depth === 0) { end = re.lastIndex; break; } }
    const blk = s.slice(k, end);
    const label = (blk.match(/aria-label="([^"]*)"/) || [, '圖'])[1];
    const cap = (blk.match(/<p class="cap">([\s\S]*?)<\/p>/) || [, ''])[1];
    s = s.slice(0, k) + `\n\n> **圖**：${label}。請開啟 [${base}](${base}) 觀看。${cap ? inline(cap) : '下方的表格列出同樣的接線。'}\n\n` + s.slice(end);
  }
  s = s.replace(/<table[^>]*>([\s\S]*?)<\/table>/g, (_, b) => table(b));
  s = s.replace(/<dl class="gloss">([\s\S]*?)<\/dl>/g, (_, b) => '\n\n' + [...b.matchAll(/<dt>([\s\S]*?)<\/dt><dd>([\s\S]*?)<\/dd>/g)].map(x => `- **${inline(x[1])}**：${inline(x[2])}`).join('\n') + '\n\n');
  s = s.replace(/<p class="key">([\s\S]*?)<\/p>/g, (_, b) => '\n\n> **重點**：' + inline(b) + '\n\n');
  s = s.replace(/<div class="warn">([\s\S]*?)<\/div>/g, (_, b) => '\n\n> **注意**：' + inline(b) + '\n\n');
  s = s.replace(/<ol>([\s\S]*?)<\/ol>/g, (_, b) => '\n\n' + [...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map((x, n) => `${n + 1}. ${inline(x[1])}`).join('\n') + '\n\n');
  s = s.replace(/<ul>([\s\S]*?)<\/ul>/g, (_, b) => '\n\n' + [...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(x => `- ${inline(x[1])}`).join('\n') + '\n\n');
  s = s.replace(/<h1>([\s\S]*?)<\/h1>/g, (_, b) => `\n\n# ${inline(b)}\n\n> 本文件與 [${base}](${base}) 內容相同。接線圖請開啟該頁面觀看。\n\n`)
    .replace(/<h2>([\s\S]*?)<\/h2>/g, (_, b) => `\n\n---\n\n## ${inline(b)}\n\n`).replace(/<h3[^>]*>([\s\S]*?)<\/h3>/g, (_, b) => `\n\n### ${inline(b)}\n\n`);
  s = s.replace(/<p[^>]*>([\s\S]*?)<\/p>/g, (_, b) => `\n\n${inline(b)}\n\n`).replace(/<footer>([\s\S]*?)<\/footer>/g, (_, b) => `\n\n---\n\n*${inline(b)}*\n\n`);
  s = s.replace(/<[^>]+>/g, '');
  s = s.split('\n').map(l => l.replace(/\s+$/, '')).join('\n').replace(/\n{3,}/g, '\n\n').trim();
  s = s.replace(/@@CODE(\d+)@@/g, (_, i) => '```cpp\n' + codes[+i].replace(/\s+$/, '') + '\n```');
  const out = file.replace(/\.html$/, '.md');
  fs.writeFileSync(out, s + '\n');
  console.log(out, '|', s.split('\n').length, '行 |', codes.length, '段程式');
}

process.argv.slice(2).forEach(convert);
