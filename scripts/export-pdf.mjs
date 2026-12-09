// Xuất các file Markdown cần nộp sang PDF (pdf/<tên>.pdf) bằng Chromium của Playwright.
// Khối ```mermaid được render bằng Mermaid (tải từ CDN) trước khi in.
// Cách chạy: npm install && node scripts/export-pdf.mjs
import { readFileSync, mkdirSync, existsSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import MarkdownIt from 'markdown-it';
import { chromium } from '@playwright/test';

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const FILES = [
  'README.md',
  'docs/HW06_Report.md',
  'docs/Bug_Report.md',
  'docs/Postman_Features.md',
  'docs/CI_CD_Report.md',
  'docs/OpenAPI_Audit.md',
  'generator/pseudocode.md',
  'ai/AI_Audit_Report.md',
  'ai/AI_Critique.md',
  'ai/forms/AI-03_Disclosure_Form.md',
  'ai/forms/AI-04_Reflective_Statement.md',
];

const md = new MarkdownIt({ html: true, linkify: true });
const defaultFence = md.renderer.rules.fence;
md.renderer.rules.fence = (tokens, idx, options, env, self) => {
  const t = tokens[idx];
  if (t.info.trim() === 'mermaid') return `<div class="mermaid">${md.utils.escapeHtml(t.content)}</div>`;
  return defaultFence(tokens, idx, options, env, self);
};
const CSS = `body{font:10.5px/1.45 "Segoe UI",Arial,sans-serif;color:#1a1a1a;margin:0}
h1{font-size:20px;border-bottom:2px solid #333;padding-bottom:4px}h2{font-size:16px;margin-top:22px;border-bottom:1px solid #bbb}
h3{font-size:13px}table{border-collapse:collapse;width:100%;margin:6px 0}tr{page-break-inside:avoid}
th,td{border:1px solid #999;padding:3px 5px;vertical-align:top;text-align:left;word-break:break-word}th{background:#eee}
code{font:9.5px Consolas,monospace;background:#f3f3f3;padding:0 2px}pre{background:#f3f3f3;padding:6px;white-space:pre-wrap}
blockquote{border-left:3px solid #aaa;margin:6px 0;padding:2px 10px;color:#333;background:#fafafa}img{max-width:100%}
.mermaid{text-align:center;page-break-inside:avoid}`;
const MERMAID = '<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"></script>';

mkdirSync(join(REPO, 'pdf'), { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage();
for (const f of FILES) {
  const src = join(REPO, f);
  // Ảnh local được nhúng dạng data URI (Chromium chặn tải file:// khi nội dung nạp bằng setContent)
  const body = md.render(readFileSync(src, 'utf8')).replace(/src="([^"]+\.(png|jpe?g))"/gi, (m, rel, ext) => {
    const f = join(dirname(src), decodeURIComponent(rel));
    if (/^https?:/i.test(rel) || !existsSync(f)) return m;
    const mime = ext.toLowerCase() === 'png' ? 'image/png' : 'image/jpeg';
    return `src="data:${mime};base64,${readFileSync(f).toString('base64')}"`;
  });
  const base = pathToFileURL(dirname(src) + '/').href;
  const hasMermaid = body.includes('class="mermaid"');
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><base href="${base}"><style>${CSS}</style>${hasMermaid ? MERMAID : ''}</head><body>${body}</body></html>`, { waitUntil: 'load' });
  if (hasMermaid) {
    await page.evaluate(async () => { mermaid.initialize({ startOnLoad: false, theme: 'default' }); await mermaid.run(); });
  }
  const out = join(REPO, 'pdf', basename(f).replace(/\.md$/, '.pdf'));
  await page.pdf({ path: out, format: 'A4', landscape: true, margin: { top: '12mm', bottom: '12mm', left: '10mm', right: '10mm' }, printBackground: true });
  console.log('PDF:', out);
}
await browser.close();
