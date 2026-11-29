"""POPS4 Filing Boards as a Textual panel. pip install textual ; python textual_panel.py GEF
Drop BoardsPanel into any Textual terminal. Reporting, not advice."""
import sys
from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import DataTable, Footer, Input, Static, TabbedContent, TabPane
from textual import work
from rich.text import Text
from pops4_boards import Boards, money


class BoardsPanel(Vertical):
    def __init__(self, boards=None, ticker="GEF", **kw):
        super().__init__(**kw)
        self.boards, self.ticker, self.cursor = boards or Boards("pops4-textual-example/1.0"), ticker, None

    def compose(self) -> ComposeResult:
        yield Input(value=self.ticker, placeholder="ticker", id="ticker")
        yield Static("", id="head", markup=False)
        with TabbedContent():
            with TabPane("Events", id="t-events"):
                yield DataTable(id="events")
            with TabPane("Sealed forecasts", id="t-forecasts"):
                yield DataTable(id="forecasts")
            with TabPane("Filings", id="t-filings"):
                yield DataTable(id="filings")

    def on_mount(self):
        self.query_one("#events", DataTable).add_columns("SEC accepted", "Ticker", "What", "Filing")
        self.query_one("#forecasts", DataTable).add_columns("Sealed", "Low", "High", "Graded", "Actual")
        self.query_one("#filings", DataTable).add_columns("Filed", "Form", "Items")
        self.load(self.ticker)
        self.poll()
        self.set_interval(120, self.poll)

    def on_input_submitted(self, e):
        self.load(e.value)

    def head(self, text):
        self.query_one("#head", Static).update(Text(text))

    @work(thread=True, exclusive=True, group="company")
    def load(self, ticker):
        ui = self.app.call_from_thread
        try:
            c, f = self.boards.company(ticker), self.boards.forecasts(ticker)
        except Exception as e:
            return ui(self.head, str(e) if isinstance(e, ValueError) else "The Boards did not answer. Try again.")
        if not c.get("name"):
            return ui(self.head, "No such company.")
        ui(self.show, c, f)

    def show(self, c, f):
        self.head("%s (%s)  revenue %s, year ended %s%s" % (c["name"], c["ticker"], money(c["reported"]["revenue"]), c["figures_for_year_ended"], "   BEHIND its newest annual report" if c["behind_newest_report"] else ""))
        a, b = self.query_one("#forecasts", DataTable), self.query_one("#filings", DataTable)
        a.clear()
        b.clear()
        for x in f:
            a.add_row(x["sealed_at"][:10], money(x["low"]), money(x["high"]), x["state"], money(x["actual"]) if x["actual"] else "not yet")
        for x in c["filings"] or []:
            b.add_row(x["filed"], x["form"], Text("; ".join(x.get("items") or [])[:60]))

    @work(thread=True, exclusive=True, group="events")
    def poll(self):
        try:
            rows, self.cursor = self.boards.changes(self.cursor)
        except Exception:
            return
        self.app.call_from_thread(self.add, rows)

    def add(self, rows):
        t = self.query_one("#events", DataTable)
        for e in rows:
            if e["id"] not in t.rows:
                t.add_row((e.get("sec_accepted") or e["posted"])[5:16], e.get("ticker") or "-", Text(e["what"][:50]), e["form"], key=e["id"])


class Demo(App):
    TITLE = "POPS4 Filing Boards"
    BINDINGS = [("q", "quit", "Quit")]
    CSS = "BoardsPanel { height: 1fr; } #head { padding: 0 1; height: 2; } DataTable { height: 1fr; }"

    def __init__(self, ticker="GEF"):
        super().__init__()
        self.t = ticker

    def compose(self):
        yield BoardsPanel(ticker=self.t)
        yield Footer()


if __name__ == "__main__":
    Demo(sys.argv[1] if len(sys.argv) > 1 else "GEF").run()
