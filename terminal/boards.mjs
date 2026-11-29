// POPS4 Filing Boards in JavaScript: no key, no packages. node boards.mjs GEF
const SITE = "https://www.pops4.com/boards", H = { headers: { "user-agent": "pops4-boards-example-js/1.0" } }, get = async (p) => { const r = await fetch(SITE + p, H); if (!r.ok) throw new Error(r.status + " " + p); return r.json(); };
export const events = async (q = {}) => (await get("/now.json?" + new URLSearchParams({ days: 7, limit: 50, ...q }))).events;
export const company = (t) => get("/company/" + encodeURIComponent(t) + ".json");
export const forecasts = async (t) => (await get("/scorecard.json")).ledger.filter((x) => x.t === t).map((x) => ({ sealed: x.at, low: x.lo, high: x.hi, state: x.s, actual: x.actual ?? null, receipt: x.h }));
if (process.argv[2]) { const t = process.argv[2].toUpperCase(), c = await company(t); console.log(c.name, c.metrics?.fiscalYearEnd, c.metrics?.revenue); console.table(await forecasts(t)); console.table((await events()).slice(0, 5).map((e) => ({ accepted: e.sec_accepted, ticker: e.ticker, what: e.what, minutes: e.minutes_after_sec }))); }
