#!/usr/bin/env node
// Runs one workflow folder's Apify Actor from any scheduler (cron, GitHub Actions, Windows Task Scheduler) and writes
// output.json and output.csv beside it. Usage: node shared/run-actor.mjs <folder> [--dry] [--local-sample]
//   --dry           print the request that would be sent; send nothing; needs no token
//   --local-sample  apply the folder's filter to sample-output.json instead of calling Apify (free test)
// Needs APIFY_TOKEN in the environment for a real run (Apify Console > Settings > API & Integrations).
import fs from 'node:fs';
import path from 'node:path';
const [folder, ...flags] = process.argv.slice(2);
if (!folder) { console.error('usage: node shared/run-actor.mjs <folder> [--dry] [--local-sample]'); process.exit(2); }
const dir = path.resolve(folder);
const cfg = JSON.parse(fs.readFileSync(path.join(dir, 'config.json'), 'utf8'));
const input = cfg.input ?? JSON.parse(fs.readFileSync(path.join(dir, cfg.input_file ?? 'actor-input.json'), 'utf8'));
const url = `https://api.apify.com/v2/acts/${cfg.actor}/run-sync-get-dataset-items?timeout=300&format=json&clean=true`;
const dry = flags.includes('--dry'), local = flags.includes('--local-sample');
function keep(rows) {
  if (!cfg.filter) return rows;
  const rx = new RegExp(cfg.filter.env && process.env[cfg.filter.env] ? process.env[cfg.filter.env] : cfg.filter.regex, 'i');
  return rows.filter((r) => rx.test(cfg.filter.fields.map((f) => r[f] ?? '').join(' ')));
}
function csv(rows) {
  const cols = cfg.csv_columns ?? Object.keys(rows[0] ?? {});
  const esc = (v) => { const s = v == null ? '' : typeof v === 'object' ? JSON.stringify(v) : String(v); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
  return [cols.join(','), ...rows.map((r) => cols.map((c) => esc(r[c])).join(','))].join('\n') + '\n';
}
if (dry) { console.log(JSON.stringify({ POST: url, headers: { Authorization: 'Bearer $APIFY_TOKEN' }, body: input, price: cfg.price, store: cfg.store }, null, 1)); process.exit(0); }
let rows;
if (local) {
  rows = JSON.parse(fs.readFileSync(path.join(dir, 'sample-output.json'), 'utf8'));
} else {
  const token = process.env.APIFY_TOKEN; if (!token) { console.error('APIFY_TOKEN is not set'); process.exit(2); }
  const r = await fetch(url, { method: 'POST', headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' }, body: JSON.stringify(input) });
  if (!r.ok) { console.error(`Apify HTTP ${r.status}: ${(await r.text()).slice(0, 400)}`); process.exit(1); }
  rows = await r.json();
}
let kept = keep(rows);
if (cfg.dedupe_key) { // drop filings already written on an earlier run (seen.json beside the output)
  const seenPath = path.join(dir, 'seen.json'); const seen = new Set(fs.existsSync(seenPath) ? JSON.parse(fs.readFileSync(seenPath, 'utf8')) : []);
  kept = kept.filter((x) => !seen.has(x[cfg.dedupe_key])); for (const x of kept) seen.add(x[cfg.dedupe_key]);
  fs.writeFileSync(seenPath, JSON.stringify([...seen].slice(-5000)));
}
fs.writeFileSync(path.join(dir, 'output.json'), JSON.stringify(kept, null, 1));
fs.writeFileSync(path.join(dir, 'output.csv'), csv(kept));
console.log(`${cfg.title}: ${rows.length} rows returned, ${kept.length} kept -> ${path.join(folder, 'output.csv')} (${cfg.price}; this run ${local ? 'read the local sample, nothing charged' : 'ran on Apify'})`);
