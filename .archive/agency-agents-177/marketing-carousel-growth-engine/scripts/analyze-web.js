#!/usr/bin/env node
/**
 * analyze-web.js — Playwright 网站业务调研
 * 用法: node analyze-web.js [url] [out.json]
 *   url      目标网站（默认 https://example.com）
 *   out.json 输出路径（默认 /tmp/carousel/analysis.json）
 * 依赖: playwright chromium（node 找不到时自动 fallback 到 hermes-agent 的 node_modules）
 * 输出: 品牌提取 / 内容要点 / 内部页面导航 / 竞品信号 / 垂类分类 / 钩子+痛点 / 视觉上下文
 * 失败: 网络/渲染失败 -> 写降级 analysis.json（brand.name 用 hostname）并 exit 3，不假装成功
 */
'use strict';
const fs = require('fs');
const path = require('path');
const https = require('https');

let pw;
try { pw = require('playwright'); }
catch { pw = require('/Users/zhangqing/.hermes/hermes-agent/node_modules/playwright'); }

const URL = (process.argv[2] || 'https://example.com').trim();
const OUT = process.argv[3] || '/tmp/carousel/analysis.json';

// 已知 SaaS 竞品信号（命中正文即记录）
const COMPETITOR_HINTS = ['notion','slack','zoom','airtable','figma','figjam','canva','asana','trello',
  'linear','jira','github','vercel','netlify','stripe','shopify','figma','intercom','drift','mixpanel',
  'amplitude','posthog','hubspot','salesforce','close','attio','apollo','clay','instantly','lempod',
  'heyroo','omneky','zapier','make.com','n8n','retool'];
const CATEGORY_RULES = [
  { k: 'devtools',   rx: /api|sdk|dev|developer|deploy|serverless|kubernetes|cloud/i, hooks: ['How we shipped in minutes, not sprints','The dev tool that stops you from context-switching','Cut your deploy time by 80%'], pains: ['Slow CI blocks every launch','Config sprawl across teams','Debugging eats the day'] },
  { k: 'ecommerce',  rx: /shop|store|cart|checkout|product|merch|dropship/i, hooks: ['Your store, 3x faster checkouts','The one tweak that doubled AOV','Why your cart abandonment is a leak'], pains: ['Mobile checkout drops half your sales','Slow pages kill conversion','Returns wreck your margin'] },
  { k: 'health',     rx: /clinic|patient|telehealth|wellness|therapy|fit|sleep|nutrition/i, hooks: ['The habit that changed recovery','Sleep, tracked and fixed','Your patient, in 10 minutes'], pains: ['No-shows wreck scheduling','Care coordination is manual','Patients disengage'] },
  { k: 'finance',    rx: /invoice|ledger|budget|account|invoice|tax|payroll|fund|invest/i, hooks: ['Books closed in days, not weeks','The invoice that never chases','Stop guessing your cash flow'], pains: ['Month-end close drags on','Reconciling by hand','Cash surprises'] },
  { k: 'education',  rx: /course|student|learn|curriculum|class|tutor|bootcamp/i, hooks: ['Cohort retention, solved','The LMS your students actually finish','Learning that sticks'], pains: ['Students drop off week one','Content production is slow','Grading scales poorly'] },
  { k: 'creator',    rx: /video|creator|social|podcast|stream|content|newsletter|tiktok|instagram|youtube/i, hooks: ['One reel, every platform','Your audience, on autopilot','Stop posting blind'], pains: ['Cross-posting burns hours','Analytics are scattered','Content fatigue'] },
];
function categorize(text){
  let best = null, bs = 0;
  for (const c of CATEGORY_RULES){
    const hits = (text.match(c.rx)||[]).length;
    if (hits > bs){ bs = hits; best = c; }
  }
  return best ? { category: best.k, confidence: Math.min(bs,5), hooks: best.hooks, pains: best.pains }
             : { category: 'general', confidence: 0, hooks: ['What we did in one afternoon','The mistake costing you daily','Behind the number'], pains: ['Manual work piles up','No clear north-star metric','Tooling doesn\'t connect'] };
}

function extractCtx(page){
  const r = page.$$eval && null; // placeholder
  return page.evaluate(() => {
    const txt = (document.body && document.body.innerText || '').trim();
    const comp = Array.from(document.querySelectorAll('a[href]'))
      .map(a=>({text:(a.textContent||'').trim(), href:a.href}))
      .filter(a=>a.text && a.text.length<=24);
    const cs = getComputedStyle(document.body);
    const link = document.querySelector('a');
    const ls = link ? getComputedStyle(link).color : '';
    const brand = {
      name: (document.title||'').split(' | ')[0].trim() || document.body?.id,
      logo: document.querySelector('img[src*="logo"], img[class*="logo"]')?.getAttribute('src') || null,
      favicon: document.querySelector('link[rel*="icon"]')?.href || null,
      colors: [cs.backgroundColor, cs.color, ls].filter(Boolean),
      fonts: [cs.fontFamily].filter(Boolean),
    };
    const cta = Array.from(document.querySelectorAll('a,button'))
      .map(e=>(e.textContent||'').trim()).filter(t=>t && t.length<=28)
      .filter(t=>/sign up|get started|try|book|schedule|demo|start|join|buy|purchase|create/i.test(t)).slice(0,8);
    const competitors = (window.__compHints||[]);
    return {
      title: document.title,
      metaDesc: document.querySelector('meta[name="description"]')?.content || '',
      brand, text: txt.slice(0,6000), textLen: txt.length, links: comp.slice(0,40), cta, competitors,
    };
  });
}

async function main(){
  fs.mkdirSync(path.dirname(OUT),{recursive:true});
  const browser = await pw.chromium.launch({headless:true});
  const ctx = await browser.newContext({userAgent:'Mozilla/5.0 (compatible; carousel-bot/1.0)'});
  const page = await ctx.newPage();
  const analysis = { url: URL, analyzedAt: new Date().toISOString(), pages: [], brand:{}, content:{}, category:null, competitors:[], visualContext:null, status:'ok' };
  try {
    await page.goto(URL,{waitUntil:'networkidle', timeout:30000});
    const home = extractCtx(page);
    analysis.brand = home.brand;
    analysis.content = { title: home.title, metaDescription: home.metaDesc, cta: home.cta };
    const navSet = new Set();
    for (const l of home.links){
      if (/pricing|price|plans|features|about|review|testimonial|contact|faq|integrations/i.test(l.text)) navSet.add(l.href);
      if (navSet.size>=4) break;
    }
    for (const u of [...navSet]){
      try{
        await page.goto(u,{waitUntil:'load', timeout:20000});
        const sub = extractCtx(page);
        analysis.pages.push({ url:u, title:sub.title, text:(sub.text||'').slice(0,1200) });
      }catch(e){ analysis.pages.push({ url:u, error:String(e.message).split('\n')[0] }); }
    }
    const allText = [home.title, home.metaDesc, home.text, ...analysis.pages.map(p=>p.text||'')].join('\n').toLowerCase();
    analysis.competitors = COMPETITOR_HINTS.filter(c=>allText.includes(c.toLowerCase()));
    analysis.category = categorize(allText);
    analysis.visualContext = { colors: home.brand.colors, fonts: home.brand.fonts, aspect:'9:16', size:'768x1376', note:'6 张视觉统一轮播；底部 20% 留白无文字' };
    if (!analysis.brand.name) analysis.brand.name = new URL(URL).hostname;
  } catch(e){
    analysis.status='degraded';
    analysis.error = String(e.message||e).split('\n')[0];
    analysis.brand.name = new URL(URL).hostname;
    analysis.category = categorize('');
    console.error('analyze-web degraded:', analysis.error);
  } finally { await browser.close(); }
  fs.writeFileSync(OUT, JSON.stringify(analysis,null,2));
  console.log('WROTE', OUT, analysis.status);
  process.exit(analysis.status==='ok'?0:3);
}
main().catch(e=>{ console.error('FATAL', e.message); process.exit(1); });
