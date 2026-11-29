# POPS4 Filing Boards, inside your terminal
Working examples by Huang Goodman / POPS4. No key. The Boards are plain SEC-filing data for your own program; Tansaku is plain mathematics. Licence as this repository: CC BY 4.0.

**Any AI agent (MCP, streamable HTTP)**
```json
{ "mcpServers": { "pops4-boards": { "type": "http", "url": "https://www.pops4.com/boards/mcp" }, "pops4-math": { "type": "http", "url": "https://pops4-tansaku.billing-010.workers.dev/mcp" } } }
```
**Python**: `python pops4_boards.py GEF`
**JavaScript**: `node boards.mjs GEF`
**Textual**: `pip install textual`, then `python textual_panel.py GEF` (tested with Textual 8.2.8, MIT licence)
**OpenBB-style backend (not verified inside OpenBB Workspace)**: `python openbb_backend.py`, then add `http://127.0.0.1:7779` as a data backend. Six panels: events, sealed forecasts, company figures, filings, merger terms, the graded record. Written to OpenBB's published backend layout and tested only by itself. Not affiliated with OpenBB.

Reading changes: `rows, cursor = b.changes(cursor)`. Keep the cursor, even for days; nothing is skipped and some rows repeat. Events are 10-Ks, 10-Qs and 8-Ks with an event item; an 8-K holding only general disclosures (7.01, 8.01, 9.01) comes only if you add `include=all`, as type `other-disclosure` (kept from 29 Nov 2026). Please read no faster than once a minute (the feed is refreshed every two).
Data CC BY 4.0: "POPS4, Edgar & Edgarette". Each row links to its SEC filing, which is the record. Reporting, not advice.
