#!/usr/bin/env node
/*
 * 墨韵 · 朗读音频元数据汇总
 *
 * 把 audio/<id>.json 里的“正文起始时间”和“总时长”汇总成 audio/meta.js，
 * 供 game/ 的「听音辨诗」在纯前端直接读取（file:// 下也能用，不依赖 fetch）。
 *
 * 用法：node tools/gen_audio_meta.js
 * 说明：规则为「前 hdr 条 cue 是标题/朝代作者，其后即正文」。
 */
const fs = require('fs');
const path = require('path');

const AUDIO_DIR = path.join(__dirname, '..', 'audio');
const OUT = path.join(AUDIO_DIR, 'meta.js');

const meta = {};
for (const name of fs.readdirSync(AUDIO_DIR)) {
  if (!name.endsWith('.json') || name === 'index.json') continue;
  let j;
  try { j = JSON.parse(fs.readFileSync(path.join(AUDIO_DIR, name), 'utf8')); } catch (e) { continue; }
  const id = j.id || name.replace(/\.json$/, '');
  const cues = Array.isArray(j.cues) ? j.cues : [];
  const hdr = +j.hdr || 0;
  const bodyCue = cues[hdr];
  if (!bodyCue) continue;
  meta[id] = [+Number(bodyCue.t).toFixed(2), +Number(j.dur || 0).toFixed(2)];
}

const banner = '/* 墨韵 · 音频元数据（自动生成，请勿手改）：id -> [正文起始秒, 总时长秒] */\n';
fs.writeFileSync(OUT, banner + 'window.POETRY_AUDIO_META = ' + JSON.stringify(meta) + ';\n', 'utf8');
console.log('wrote', OUT, 'entries', Object.keys(meta).length);
