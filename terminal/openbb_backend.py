"""POPS4 Filing Boards as a custom backend for OpenBB Workspace. Runs on the user's own computer; standard library only.

    python openbb_backend.py        then add http://127.0.0.1:7779 as a data backend in OpenBB Workspace.

Not affiliated with OpenBB. Serves /widgets.json, /apps.json and one JSON address for each panel.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
from pops4_boards import Boards

B, ORIGINS = Boards("pops4-openbb-example/1.0"), ("https://pro.openbb.co",)
T = [{"paramName": "ticker", "value": "GEF", "label": "Ticker", "type": "text", "description": "Company ticker"}]


def widget(name, about, at, cols, params=()):
    return {"name": name, "description": about, "category": "Filings", "type": "table", "endpoint": at, "gridData": {"w": 20, "h": 9}, "source": "POPS4 Filing Boards (SEC filings), CC BY 4.0", "params": list(params), "data": {"table": {"showAll": True, "columnsDefs": [{"field": f, "headerName": h} for f, h in cols]}}}


WIDGETS = {
    "pops4_events": widget("Corporate events from SEC filings", "Each event with the time the SEC accepted it and the minutes until it was ready", "events", [("sec_accepted", "SEC accepted"), ("ticker", "Ticker"), ("company", "Company"), ("what", "What"), ("minutes_after_sec", "Minutes"), ("filing", "Filing")]),
    "pops4_forecasts": widget("Forecasts sealed before the result", "Revenue ranges, how each was graded, misses kept", "forecasts", [("sealed_at", "Sealed"), ("ticker", "Ticker"), ("low", "Low"), ("high", "High"), ("state", "State"), ("actual", "Actual"), ("receipt", "Receipt")], T),
    "pops4_company": widget("Company figures", "Reported and derived figures, and whether they trail the newest annual report", "company", [("kind", "Kind"), ("item", "Item"), ("value", "Value")], T),
    "pops4_filings": widget("Latest filings", "From the company card", "filings", [("filed", "Filed"), ("form", "Form"), ("items", "Items"), ("url", "Filing")], T),
    "pops4_deal_terms": widget("Merger terms from the proxy", "Price and fees as stated, with the sentence quoted", "deal_terms", [("date", "Date"), ("company", "Company"), ("term", "Term"), ("amount", "Amount"), ("quote", "Quote"), ("proxy", "Proxy")], T),
    "pops4_record": widget("The graded record", "Counts of sealed forecasts: hit, miss, void, open", "record", [("item", "Item"), ("value", "Value")]),
}


def company(q):
    c = B.company(q["ticker"])
    if not c.get("name"):
        return [{"kind": "answer", "item": "company", "value": "not found"}]
    return [{"kind": "status", "item": "year ended", "value": c["figures_for_year_ended"]}, {"kind": "status", "item": "behind its newest annual report", "value": "yes" if c["behind_newest_report"] else "no"}] + [{"kind": k, "item": i, "value": v} for k in ("reported", "derived") for i, v in c[k].items()]


def deal_terms(q):
    return [{"date": r["date"], "company": r["company"], "term": k, "amount": v.get("amount"), "quote": v.get("quote"), "proxy": r["proxy"]} for r in B.deal_terms(q["ticker"]) for k, v in r.items() if isinstance(v, dict) and "amount" in v]


R = {"/events": lambda q: B.events(limit=200), "/forecasts": lambda q: B.forecasts(q["ticker"]), "/company": company, "/filings": lambda q: [{**f, "items": "; ".join(f.get("items") or [])} for f in B.company(q["ticker"]).get("filings") or []], "/deal_terms": deal_terms, "/record": lambda q: [{"item": k, "value": v} for k, v in B.record().items()], "/widgets.json": lambda q: WIDGETS, "/apps.json": lambda q: []}


class H(BaseHTTPRequestHandler):
    def _send(self, code, data):
        out = json.dumps(data).encode()
        self.send_response(code)
        if self.headers.get("Origin") in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", self.headers["Origin"])
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "*")
            self.send_header("Vary", "Origin")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def do_OPTIONS(self):
        self._send(200, {})

    def do_GET(self):
        u = urlsplit(self.path)
        f = R.get(u.path)
        if not f:
            return self._send(404, {"error": "not here"})
        try:
            self._send(200, f({"ticker": "GEF", **{k: v[0] for k, v in parse_qs(u.query).items()}}))
        except ValueError as e:
            self._send(400, {"error": str(e)})
        except Exception:
            self._send(502, {"error": "the Boards did not answer; try again"})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 7779), H).serve_forever()
