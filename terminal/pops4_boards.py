"""POPS4 Filing Boards inside any Python terminal. Standard library only. No key. Data CC BY 4.0 (POPS4, Edgar & Edgarette).

    from pops4_boards import Boards
    b = Boards("my-terminal/1.0")
    b.events(ticker="NKE"); b.company("CLX"); b.forecasts("GEF"); b.new_events()

Every row links to its SEC filing. Reported, derived and forecast figures are labelled. Reporting, not advice.
"""
import gzip, json, re, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

SITE, MATH = "https://www.pops4.com/boards", "https://pops4-tansaku.billing-010.workers.dev"


class Boards:
    def __init__(self, agent="pops4-boards-example/1.0", site=SITE, math=MATH):
        self.agent, self.site, self.math, self._kept, self._seen = agent, site, math, {}, None

    def _get(self, url, keep=60, body=None):
        hit = self._kept.get(url)
        if body is None and hit and time.time() - hit[0] < keep:
            return hit[1]
        q = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(), headers={"User-Agent": self.agent, "Accept": "application/json", "Accept-Encoding": "gzip", "Content-Type": "application/json"})
        try:
            r = urllib.request.urlopen(q, timeout=30)
        except urllib.error.HTTPError as e:
            if e.code in (300, 404):
                return {"ok": False, "name": None, "status": e.code}
            raise
        with r:
            raw = r.read()
            raw = gzip.decompress(raw) if r.headers.get("Content-Encoding") == "gzip" else raw
        out = json.loads(raw)
        if body is None:
            self._kept[url] = (time.time(), out)
        return out

    @staticmethod
    def _ticker(t):
        t = str(t).strip().upper()
        if not re.fullmatch(r"[A-Z0-9.\-]{1,10}", t):
            raise ValueError("not a ticker or SEC number")
        return t

    def events(self, days=7, limit=100, ticker=None, kind=None):
        q = {"days": days, "limit": limit}
        if ticker:
            q["ticker"] = self._ticker(ticker)
        if kind:
            q["type"] = kind
        return self._get(self.site + "/now.json?" + urllib.parse.urlencode(q))["events"]

    def new_events(self, days=4):
        """Events not returned before, by id. A filing found late is still returned, which a time cursor would miss."""
        rows = self.events(days=days, limit=5000)
        fresh = [e for e in rows if self._seen is None or e["id"] not in self._seen]
        self._seen = {e["id"] for e in rows}
        return fresh

    def changes(self, cursor=None, pages=50):
        """(events, next cursor). Keep the cursor and pass it next time, even days later: nothing is skipped, some rows repeat."""
        out = {}
        for _ in range(pages):
            d = self._get(self.site + "/now/changes.json?limit=1000" + ("&cursor=" + urllib.parse.quote(cursor) if cursor else ""), 20)
            if d.get("gap"):
                raise RuntimeError(d["gap_means"])
            out.update((e["id"], e) for e in d["events"])
            cursor = d["next_cursor"] or cursor
            if not d["has_more"]:
                break
        return list(out.values()), cursor

    def speed(self, days=7):
        """Minutes from SEC acceptance to availability, measured from the feed's own two timestamps."""
        t = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
        m = {e["accession"]: (t(e["posted"]) - t(e["sec_accepted"])).total_seconds() / 60 for e in self.events(days, 5000)}
        v = sorted(m.values())
        return {"filings": len(v), "median_minutes": round(v[len(v) // 2], 2) if v else None, "within_3": sum(x <= 3 for x in v), "within_15": sum(x <= 15 for x in v), "slowest": round(v[-1], 1) if v else None}

    def company(self, ticker):
        d = self._get(self.site + "/company/" + self._ticker(ticker) + ".json", 300)
        if not d.get("ok"):
            return d
        m = d.get("metrics") or {}
        annual = [f for f in d.get("filings", []) if f["form"] in ("10-K", "20-F", "40-F")]
        # A card whose year ended long before its newest annual report is behind: say so, never pass it as current.
        end, filed = m.get("fiscalYearEnd"), annual[0]["filed"] if annual else None
        new = d.get("newerAnnualReport") or {}
        filed = new.get("filed") or filed
        behind = bool(new) or bool(end and filed and (datetime.fromisoformat(filed) - datetime.fromisoformat(end)).days > 300)
        return {"name": d["name"], "ticker": d["ticker"], "cik": d["cik"], "figures_for_year_ended": end, "newest_annual_report_filed": filed, "behind_newest_report": behind, "reported": {"revenue": m.get("revenue")}, "derived": {k: v for k, v in m.items() if k not in ("revenue", "fiscalYearEnd") and isinstance(v, (int, float))}, "read_from_filing": (d.get("figuresFromFiling") or {}).get("url"), "backtest": d.get("backtest"), "cash_flow": d.get("cashFlow"), "summary": d.get("summary"), "filings": d.get("filings"), "cite": d.get("cite"), "page": d.get("page")}

    def reports(self, ticker):
        return self._get(self.site + "/work/" + self._ticker(ticker) + ".json", 300)

    def forecasts(self, ticker=None, state=None):
        """Ranges sealed before the result, with how each was graded. Misses and voids are kept."""
        L = self._get(self.site + "/scorecard.json", 3600)["ledger"]
        rows = [{"ticker": x["t"], "company": x["n"], "sealed_at": x["at"], "method": x["m"], "low": x["lo"], "high": x["hi"], "state": x["s"], "actual": x.get("actual"), "for_year_ended": x.get("end"), "graded_at": x.get("scoredAt"), "receipt": x["h"]} for x in L]
        return [r for r in rows if (not ticker or r["ticker"] == self._ticker(ticker)) and (not state or r["state"] == state)]

    def record(self):
        s = self._get(self.site + "/status.json", 300)
        return {k: s.get(k) for k in ("state", "newestFiling", "ledger", "open", "scored", "hit", "miss", "void", "method")}

    def deal_terms(self, ticker):
        return [r for r in self._get(self.site + "/deal-terms.json", 3600)["rows"] if r.get("ticker") == self._ticker(ticker)]

    # Mathematics before inference: plain computation, no AI, nothing sent is kept.
    def how_many_really(self, items, links=None, candidates=None):
        return self._get(self.math + "/really", body={"items": items, "links": links or {}, "candidates": candidates or []})

    def examine(self, columns, names=None):
        return self._get(self.math + "/examine", body={"columns": columns, "names": names or []})


def money(x):
    if not isinstance(x, (int, float)):
        return "not stated"
    for n, s in ((1e12, "T"), (1e9, "B"), (1e6, "M")):
        if abs(x) >= n:
            return "$%.1f%s" % (x / n, s)
    return "$%s" % format(x, ",.0f")


def terminal(b, ticker):
    c = b.company(ticker)
    print("=" * 78 + "\n" + str(c.get("name", ticker)), "|", c.get("ticker"), "\n" + "=" * 78)
    print("REPORTED  revenue", money((c.get("reported") or {}).get("revenue")), "| year ended", c.get("figures_for_year_ended"), "| BEHIND its newest annual report, filed " + c["newest_annual_report_filed"] if c.get("behind_newest_report") else "")
    print("SUMMARY  ", (c.get("summary") or "")[:150])
    print("\nSEALED BEFORE THE RESULT")
    for f in b.forecasts(ticker)[:4]:
        print("  ", f["sealed_at"][:10], money(f["low"]), "to", money(f["high"]), "|", f["state"], "| actual", money(f["actual"]) if f["actual"] else "not yet", "|", f["method"])
    print("\nLATEST FILINGS")
    for f in (c.get("filings") or [])[:4]:
        print("  ", f["filed"], f["form"], "; ".join(f.get("items") or [])[:70])
    print("\nOVERNIGHT (events, newest first)")
    for e in b.events(days=4, limit=6):
        print("  ", e["sec_accepted"][5:16], e.get("ticker") or "-", e["what"][:44], "| ready after", e["minutes_after_sec"], "min")
    print("\nSPEED", b.speed(), "\nRECORD", b.record(), "\nCITE ", c.get("cite"))


if __name__ == "__main__":
    import sys
    terminal(Boards(), sys.argv[1] if len(sys.argv) > 1 else "GEF")
