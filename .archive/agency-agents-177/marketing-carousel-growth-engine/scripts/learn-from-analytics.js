#!/usr/bin/env node
/**
 * learn-from-analytics.js — 将 Upload-Post 分析数据转化为可执行洞察
 * 用法: node learn-from-analytics.js <analytics.json> [learnings.json]
 *   analytics.json  账号指标 + 帖子数组 (字段见下；缺失字段容错)
 *   learnings.json  默认 /tmp/carousel/learnings.json（滚动100条）
 * 输出: 更新 learnings.json 并打印洞察 JSON:
 *   { bestHook, bestPublishTime, engagementTrend, visualStylePerf, nextAction }
 * 规则: 互动率 = (likes+comments)/max(impressions,1)；钩子风格按 posts[].hookType 归组
 * 失败: 入参不可读/非JSON -> exit 2；空帖子 -> 仅保留既有 learnings，标注 insufficient
 */
'use strict';
const fs = require('fs');

const [inPath, outPath] = [process.argv[2], process.argv[3] || '/tmp/carousel/learnings.json'];
let raw;
try { raw = JSON.parse(fs.readFileSync(inPath, 'utf8')); }
catch (e) { console.error(`FATAL: cannot read/parse ${inPath}: ${e.message}`); process.exit(2); }

const posts = Array.isArray(raw.posts) ? raw.posts : (Array.isArray(raw) ? raw : []);
let learnings;
try { learnings = JSON.parse(fs.readFileSync(outPath, 'utf8')); }
catch { learnings = { history: [], bestHook: null, bestPublishTime: null, notes: [] }; }
if (!learnings.history) learnings.history = [];

function rate(p){ return (Number(p.likes)||0 + Number(p.comments)||0) / Math.max(Number(p.impressions), 1); }
const scored = posts.filter(p => p && Number(p.impressions) > 0).map(p => ({ ...p, engagementRate: rate(p) }));

// 钩子风格归组：同 hookType 取平均互动率最高者
const byHook = {};
for (const p of scored){
  const k = p.hookType || 'unknown';
  (byHook[k] = byHook[k] || []).push(p.engagementRate);
}
let bestHook = null;
for (const [k, rates] of Object.entries(byHook)){
  const avg = rates.reduce((a,b)=>a+b,0)/rates.length;
  if (!bestHook || avg > bestHook.avgRate) bestHook = { hook: k, avgRate: +avg.toFixed(5), samples: rates.length };
}

// 最优发布时间：按 publishedAt 的小时/星期归组
const byTime = {};
for (const p of scored){
  if (!p.publishedAt) continue;
  const d = new Date(p.publishedAt);
  if (isNaN(d)) continue;
  const k = `weekday=${d.getDay()} hour=${d.getHours()}`;
  (byTime[k] = byTime[k] || []).push(p.engagementRate);
}
let bestPublishTime = null;
for (const [k, rates] of Object.entries(byTime)){
  const avg = rates.reduce((a,b)=>a+b,0)/rates.length;
  if (!bestPublishTime || avg > bestPublishTime.avgRate) bestPublishTime = { slot: k, avgRate: +avg.toFixed(5), samples: rates.length };
}

// 视觉风格表现（可选字段 visualStyle）
const byVis = {};
for (const p of scored){ if (p.visualStyle) (byVis[p.visualStyle] = byVis[p.visualStyle] || []).push(p.engagementRate); }
const visualStylePerf = Object.fromEntries(Object.entries(byVis).map(([k,r])=>[k, +(r.reduce((a,b)=>a+b,0)/r.length).toFixed(5)]));

// 互动趋势：按时间排序前后半对比
const trend = 'flat';
if (scored.length >= 4){
  const s = [...scored].sort((a,b)=>new Date(a.publishedAt||0)-new Date(b.publishedAt||0));
  const half = Math.floor(s.length/2);
  const f = s.slice(0,half).reduce((a,p)=>a+p.engagementRate,0)/half;
  const l = s.slice(half).reduce((a,p)=>a+p.engagementRate,0)/(s.length-half);
  trend = l > f*1.1 ? 'rising' : (l < f*0.9 ? 'falling' : 'flat');
}

// 滚动记录：本次批次入 history，保留最近 100 条帖子级记录
const stamp = { at: new Date().toISOString(), postCount: scored.length, topPost: scored.length ? { caption: (scored[0].caption||'').slice(0,80), impressions: scored[0].impressions, engagementRate: scored[0].engagementRate } : null };
learnings.history.push(stamp);
const postLevel = (learnings.postHistory || []);
postLevel.push(...scored.map(p=>({ caption:(p.caption||'').slice(0,80), hookType:p.hookType, visualStyle:p.visualStyle, publishedAt:p.publishedAt, impressions:p.impressions, engagementRate:+p.engagementRate.toFixed(5) })));
learnings.postHistory = postLevel.slice(-100);
learnings.bestHook = bestHook;
learnings.bestPublishTime = bestPublishTime;
learnings.visualStylePerf = visualStylePerf;
learnings.engagementTrend = trend;
learnings.nextAction = (!bestHook && scored.length===0)
  ? 'insufficient_data: 先跑 check-analytics.sh 获取帖子数据'
  : `钩子用「${bestHook?bestHook.hook:'unknown'}」风格；发布时间优先 ${bestPublishTime?bestPublishTime.slot:'任意'}；互动趋势 ${trend}`;
if (scored.length===0) learnings.notes.push(`${stamp.at}: 无有效帖子数据`);

fs.mkdirSync(require('path').dirname(outPath),{recursive:true});
fs.writeFileSync(outPath, JSON.stringify(learnings,null,2));
console.log(JSON.stringify({ updated: outPath, bestHook, bestPublishTime, visualStylePerf, engagementTrend: trend, nextAction: learnings.nextAction }, null, 2));
