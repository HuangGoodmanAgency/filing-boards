# Generates n8n.json, make.json, github-action.yml and config.json for the six workflows. Run: python shared/build.py
# No secrets inside: n8n uses a Header Auth credential named "Apify API token"; Make and GitHub read APIFY_TOKEN.
import json, os, uuid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items?timeout=300&format=json&clean=true"
STORE = {
 "leads": ("pops4~sec-executive-appointments-and-departures", "https://apify.com/pops4/sec-executive-appointments-and-departures", "New Executive Leads — CEO, CFO & CMO Job Changes", "$0.005 per change"),
 "fin":   ("pops4~sec-filings-company-financials", "https://apify.com/pops4/sec-filings-company-financials", "Company Financial Data API — 60 Metrics, One Search", "$0.004 per company"),
 "deals": ("pops4~sec-deal-events-ipo-mergers-agreements", "https://apify.com/pops4/sec-deal-events-ipo-mergers-agreements", "M&A & IPO Deal Tracker — New Deals & Financial Terms", "$0.005 per event, $0.02 per deal-terms row"),
 "saver": ("pops4~verify-numbers-tables-and-paper-claims", "https://apify.com/pops4/verify-numbers-tables-and-paper-claims", "AI Token Saver — 62% Fewer Tokens in Testing", "$0.01 per check"),
}
def nid(): return str(uuid.uuid4())
def http_node(name, actor, body_expr, x, y):
    return {"parameters": {"method": "POST", "url": API.format(actor=actor), "authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth",
            "sendBody": True, "specifyBody": "json", "jsonBody": body_expr, "options": {"timeout": 300000}},
            "id": nid(), "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": [x, y],
            "credentials": {"httpHeaderAuth": {"id": "REPLACE_WITH_YOUR_CREDENTIAL_ID", "name": "Apify API token"}}}
def cron_node(expr, x=0, y=0):
    return {"parameters": {"rule": {"interval": [{"field": "cronExpression", "expression": expr}]}}, "id": nid(), "name": "Schedule", "type": "n8n-nodes-base.scheduleTrigger", "typeVersion": 1.2, "position": [x, y]}
def filter_regex(name, left, regex, x, y):
    return {"parameters": {"conditions": {"options": {"caseSensitive": False, "leftValue": "", "typeValidation": "loose"}, "conditions": [{"id": nid(), "leftValue": left, "rightValue": regex, "operator": {"type": "string", "operation": "regex"}}], "combinator": "and"}, "options": {}},
            "id": nid(), "name": name, "type": "n8n-nodes-base.filter", "typeVersion": 2.2, "position": [x, y]}
def slack_node(name, text, x, y, channel="#filings"):
    return {"parameters": {"resource": "message", "operation": "post", "select": "channel", "channelId": {"__rl": True, "mode": "name", "value": channel}, "text": text, "otherOptions": {}},
            "id": nid(), "name": name, "type": "n8n-nodes-base.slack", "typeVersion": 2.3, "position": [x, y], "credentials": {"slackApi": {"id": "REPLACE_WITH_YOUR_CREDENTIAL_ID", "name": "Slack"}}}
def sheets_node(name, op, sheet, x, y, matching=None):
    p = {"operation": op, "documentId": {"__rl": True, "mode": "url", "value": "https://docs.google.com/spreadsheets/d/REPLACE_WITH_YOUR_SHEET_ID/edit"}, "sheetName": {"__rl": True, "mode": "name", "value": sheet}, "options": {}}
    if op in ("append", "appendOrUpdate"):
        p["columns"] = {"mappingMode": "autoMapInputData", "value": {}, "matchingColumns": matching or [], "schema": []}
    return {"parameters": p, "id": nid(), "name": name, "type": "n8n-nodes-base.googleSheets", "typeVersion": 4.5, "position": [x, y], "credentials": {"googleSheetsOAuth2Api": {"id": "REPLACE_WITH_YOUR_CREDENTIAL_ID", "name": "Google Sheets"}}}
def chain(nodes):
    c = {}
    for a, b in zip(nodes, nodes[1:]):
        c[a["name"]] = {"main": [[{"node": b["name"], "type": "main", "index": 0}]]}
    return c
def n8n(name, nodes, connections, note):
    return {"name": name, "nodes": nodes + [{"parameters": {"content": note, "height": 240, "width": 420}, "id": nid(), "name": "Read me", "type": "n8n-nodes-base.stickyNote", "typeVersion": 1, "position": [0, -300]}],
            "connections": connections, "settings": {"executionOrder": "v1", "timezone": "UTC"}, "pinData": {}, "meta": {"templateCredsSetupCompleted": False}, "tags": [{"name": "SEC filings"}, {"name": "Apify"}]}
NOTE = "{title}\nApify Store: {url}  ({price}; the start event is $0.00005 a run; no platform cost to you)\nCredential: HTTP Header Auth, name Authorization, value 'Bearer <your Apify API token>' (Apify Console > Settings > API & Integrations).\n{extra}"
def body(obj): return "=" + json.dumps(obj)

# ---------- Make blueprint helpers ----------
def mk_http(mid, actor, data, x=0):
    return {"id": mid, "module": "http:ActionSendData", "version": 3, "parameters": {"handleErrors": False, "useNewZLibDeCompress": True},
            "mapper": {"url": API.format(actor=actor), "method": "post", "headers": [{"name": "Authorization", "value": "Bearer {{var.APIFY_TOKEN}}"}, {"name": "Content-Type", "value": "application/json"}], "qs": [], "bodyType": "raw", "contentType": "application/json", "data": data, "parseResponse": True, "timeout": "300", "shareCookies": False, "ca": "", "rejectUnauthorized": True, "followRedirect": True, "useQuerystring": False, "gzip": True, "useMtls": False, "followAllRedirects": False},
            "metadata": {"designer": {"x": x, "y": 0}, "restore": {"expect": {"method": {"mode": "chose", "label": "POST"}, "headers": {"mode": "chose"}, "qs": {"mode": "chose"}, "bodyType": {"label": "Raw"}, "contentType": {"label": "JSON (application/json)"}}}, "expect": [{"name": "url", "type": "url", "label": "URL", "required": True}, {"name": "method", "type": "select", "label": "Method", "required": True}, {"name": "headers", "type": "array", "label": "Headers"}, {"name": "qs", "type": "array", "label": "Query String"}, {"name": "bodyType", "type": "select", "label": "Body type"}, {"name": "parseResponse", "type": "boolean", "label": "Parse response", "required": True}, {"name": "timeout", "type": "uinteger", "label": "Timeout"}, {"name": "contentType", "type": "select", "label": "Content type"}, {"name": "data", "type": "buffer", "label": "Request content"}]}}
def mk_iter(mid, src, x=300):
    return {"id": mid, "module": "builtin:BasicFeeder", "version": 1, "parameters": {}, "mapper": {"array": "{{%d.data}}" % src}, "metadata": {"designer": {"x": x, "y": 0}, "restore": {"expect": {"array": {"mode": "edit"}}}, "expect": [{"name": "array", "type": "array", "label": "Array", "mode": "edit", "spec": []}]}}
def mk_slack(mid, text, x=600, flt=None):
    m = {"id": mid, "module": "slack:CreateMessage", "version": 4, "parameters": {"__IMTCONN__": None}, "mapper": {"text": text, "channel": "REPLACE_WITH_CHANNEL_ID", "channelType": "public", "parseLinks": True},
         "metadata": {"designer": {"x": x, "y": 0}, "restore": {"parameters": {"__IMTCONN__": {"label": "My Slack connection", "data": {"scoped": "true", "connection": "slack2"}}}}, "parameters": [{"name": "__IMTCONN__", "type": "account", "label": "Connection", "required": True}], "expect": [{"name": "channel", "type": "text", "label": "Channel ID", "required": True}, {"name": "text", "type": "text", "label": "Text"}]}}
    if flt: m["filter"] = flt
    return m
def mk_sheet_add(mid, values, x=600, flt=None):
    m = {"id": mid, "module": "google-sheets:addRow", "version": 2, "parameters": {"__IMTCONN__": None}, "mapper": {"from": "drive", "mode": "select", "spreadsheetId": "REPLACE_WITH_YOUR_SHEET_ID", "sheetId": "Sheet1", "includesHeaders": True, "insertDataOption": "INSERT_ROWS", "valueInputOption": "USER_ENTERED", "insertUnformatted": False, "values": values},
         "metadata": {"designer": {"x": x, "y": 0}, "restore": {"parameters": {"__IMTCONN__": {"label": "My Google connection", "data": {"scoped": "true", "connection": "google"}}}}, "parameters": [{"name": "__IMTCONN__", "type": "account", "label": "Connection", "required": True}], "expect": [{"name": "spreadsheetId", "type": "text", "label": "Spreadsheet ID", "required": True}, {"name": "sheetId", "type": "text", "label": "Sheet Name", "required": True}, {"name": "values", "type": "collection", "label": "Values"}]}}
    if flt: m["filter"] = flt
    return m
def mk_filter(name, a, op, b): return {"name": name, "conditions": [[{"a": a, "o": op, "b": b}]]}
def make(name, flow, instant=False, note=""):
    return {"name": name, "flow": flow, "metadata": {"instant": instant, "version": 1, "scenario": {"roundtrips": 1, "maxErrors": 3, "autoCommit": True, "autoCommitTriggerLast": True, "sequential": False, "slots": None, "confidential": False, "dataloss": False, "dlq": False, "freshVariables": False}, "designer": {"orphans": []}, "zone": "eu1.make.com", "notes": [{"moduleIds": [1], "content": note, "isFilterNote": False}]}}

def gha(name, cron, folder, secret_env=""):
    return f"""# {name}
# Copy this file to .github/workflows/ in your repository, add the secret APIFY_TOKEN (Settings > Secrets > Actions),
# copy the folder {folder}/ and shared/ from this repository, and the workflow commits a fresh CSV on every run.
name: {name}
on:
  schedule:
    - cron: "{cron}"
  workflow_dispatch:
permissions:
  contents: write
jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
      - name: Run the Apify Actor and write CSV
        env:
          APIFY_TOKEN: ${{{{ secrets.APIFY_TOKEN }}}}{secret_env}
        run: node shared/run-actor.mjs {folder}
      - name: Commit the results
        run: |
          git config user.name "filings-bot"
          git config user.email "filings-bot@users.noreply.github.com"
          git add {folder}/output.csv {folder}/output.json
          git diff --cached --quiet || git commit -m "{name}: $(date -u +%Y-%m-%dT%H:%MZ)"
          git push
"""

W = {}
# 01 ---------------------------------------------------------------
a, url, title, price = STORE["leads"]
# Why 14:00 UTC, days=2 and no new_only: the filing's own sentence (which names the title, e.g. Chief Financial Officer)
# reaches each row at the boards' 13:15 UTC rebuild on the next business day; same-day rows carry the feed's plain line
# "Director or officer departure, election or appointment" (175 of 194 rows in the local test of 6 Dec 2026). Reading two
# days and dropping filings already seen keeps every CFO once, after its sentence has arrived.
inp = {"days": 2, "new_only": False, "min_revenue_usd": 0, "max_items": 300}
dedupe = {"parameters": {"operation": "removeItemsSeenInPreviousExecutions", "dedupeValue": "={{ $json.filing_url }}", "options": {}}, "id": nid(), "name": "Only filings not seen before", "type": "n8n-nodes-base.removeDuplicates", "typeVersion": 2, "position": [780, 0]}
n = [cron_node("0 14 * * 1-5"), http_node("New Executive Leads (Apify)", a, body(inp), 260, 0),
     filter_regex("CFO only", "={{ $json.what_the_filing_says }} {{ $json.items }}", "chief financial officer|\\bCFO\\b|principal financial officer", 520, 0),
     dedupe,
     slack_node("Post new CFOs", "=*New CFO at {{ $json.company }}* ({{ $json.ticker }}, {{ $json.sector }}, revenue {{ $json.revenue_usd }})\n{{ $json.what_the_filing_says }}\nFiled {{ $json.sec_accepted }} - <{{ $json.filing_url }}|SEC filing> - <{{ $json.company_card }}|company card>", 1040, 0, "#new-cfos")]
W["01-new-cfos-every-morning"] = dict(
    n8n=n8n("Newly appointed CFOs every morning (SEC 8-K, Apify)", n, chain(n), NOTE.format(title=title, url=url, price=price, extra="Runs 14:00 UTC Mon-Fri (09:00 New York), reads two days of officer changes, keeps the CFO lines and drops filings already posted. The filing's own sentence with the title arrives at the 13:15 UTC rebuild of the next business day, which is why the run is after it. About 30 changes a day: roughly $0.15 a day.")),
    make=make("Newly appointed CFOs every morning (SEC 8-K, Apify)", [mk_http(1, a, json.dumps(inp)), mk_iter(2, 1), mk_slack(3, "New CFO at {{2.company}} ({{2.ticker}}): {{2.what_the_filing_says}} {{2.filing_url}}", flt=mk_filter("CFO only", "{{2.what_the_filing_says}}", "text:contains:ci", "chief financial officer"))], note="Schedule the scenario every weekday at 14:00 UTC. Set the scenario variable APIFY_TOKEN. Add a Data store keyed by filing_url before the Slack module to drop filings already posted (the run reads two days). " + price),
    gha=gha("Newly appointed CFOs every morning", "0 14 * * 1-5", "01-new-cfos-every-morning"),
    config={"actor": a, "store": url, "title": title, "price": price, "input": inp, "filter": {"fields": ["what_the_filing_says", "items"], "regex": "chief financial officer|\\bCFO\\b|principal financial officer"}, "dedupe_key": "filing_url", "csv_columns": ["company", "ticker", "sector", "revenue_usd", "state", "sec_accepted", "people_named", "what_the_filing_says", "filing_url", "company_card"]})
# 02 ---------------------------------------------------------------
a, url, title, price = STORE["fin"]
inp = {"mode": "company_financials", "companies": ["AAPL", "MSFT", "JNJ", "PG", "KO", "XOM", "JPM", "BRK-B"], "include_filings": True, "include_peers": False, "new_only": True, "max_items": 200}
n = [cron_node("0 14 * * 1-5"), http_node("Company Financial Data API (Apify)", a, body(inp), 260, 0),
     slack_node("Post companies with new filings", "=*{{ $json.company }}* ({{ $json.ticker }}) filed something new. Revenue {{ $json.revenue_usd }} ({{ $json.revenue_growth_1y_pct }}% y/y), operating margin {{ $json.operating_margin_pct }}%, free cash flow {{ $json.free_cash_flow_usd }}. Warning signs: {{ $json.health_warning_signs }}. Growth profile: {{ $json.growth_profile_plain }}.\nSources: {{ $json.company_card }}", 520, 0, "#portfolio")]
W["02-portfolio-monitor"] = dict(
    n8n=n8n("Monitor every company in my portfolio (SEC filings, Apify)", n, chain(n), NOTE.format(title=title, url=url, price=price, extra="Put your holdings in the companies list (tickers, names or websites). With new_only=true a run returns, and charges, only companies whose newest SEC filing changed since the last run. 14:00 UTC weekdays follows the boards' 13:15 UTC rebuild.")),
    make=make("Monitor every company in my portfolio (SEC filings, Apify)", [mk_http(1, a, json.dumps(inp)), mk_iter(2, 1), mk_slack(3, "{{2.company}} ({{2.ticker}}) has a new filing. Revenue {{2.revenue_usd}}, operating margin {{2.operating_margin_pct}}%, warning signs: {{2.health_warning_signs}}. {{2.company_card}}")], note="Schedule every weekday at 14:00 UTC. Edit the companies list in module 1. Set APIFY_TOKEN. " + price),
    gha=gha("Monitor every company in my portfolio", "0 14 * * 1-5", "02-portfolio-monitor"),
    config={"actor": a, "store": url, "title": title, "price": price, "input": inp, "csv_columns": ["company", "ticker", "fiscal_year_end", "revenue_usd", "revenue_growth_1y_pct", "operating_margin_pct", "net_margin_pct", "free_cash_flow_usd", "cash_usd", "total_debt_usd", "current_ratio", "return_on_equity_pct", "health_warning_signs", "growth_profile_plain", "events_8k_12m", "company_card"]})
# 03 ---------------------------------------------------------------
a, url, title, price = STORE["deals"]
inp = {"event_types": ["mergers_completed", "material_agreements"], "days": 2, "new_only": True, "min_revenue_usd": 0, "max_items": 300}
COMP = "Competitor One|Competitor Two|Competitor Three"
n = [cron_node("5 10-23 * * 1-5"), http_node("M&A & IPO Deal Tracker (Apify)", a, body(inp), 260, 0),
     filter_regex("Competitors only", "={{ $json.company }} {{ $json.what_the_filing_says }}", COMP, 520, 0),
     slack_node("Alert", "=*{{ $json.event_type }}* · {{ $json.company }} ({{ $json.ticker }}) · {{ $json.form }} item {{ $json.items }}\n{{ $json.what_the_filing_says }}\nFiled {{ $json.sec_accepted }} · <{{ $json.filing_url }}|SEC filing>", 780, 0, "#competitors")]
W["03-competitor-acquisition-alerts"] = dict(
    n8n=n8n("Alerts when competitors announce acquisitions (SEC 8-K, Apify)", n, chain(n), NOTE.format(title=title, url=url, price=price, extra="Hourly during EDGAR hours, new_only=true. Replace the regex in 'Competitors only' with your competitors' names (as they appear in SEC filings). The live feed delivers the event within minutes; detailed deal terms (fees, cash per share) follow in the deal_terms event type on its own daily schedule.")),
    make=make("Alerts when competitors announce acquisitions (SEC 8-K, Apify)", [mk_http(1, a, json.dumps(inp)), mk_iter(2, 1), mk_slack(3, "{{2.event_type}}: {{2.company}} ({{2.ticker}}) {{2.what_the_filing_says}} {{2.filing_url}}", flt=mk_filter("Competitors only", "{{2.company}} {{2.what_the_filing_says}}", "text:matches:ci", COMP))], note="Schedule hourly on weekdays. Replace the competitor names in the filter. Set APIFY_TOKEN. " + price),
    gha=gha("Alerts when competitors announce acquisitions", "5 10-23 * * 1-5", "03-competitor-acquisition-alerts", "\n          COMPETITORS: ${{ vars.COMPETITORS }}"),
    config={"actor": a, "store": url, "title": title, "price": price, "input": inp, "filter": {"fields": ["company", "what_the_filing_says"], "regex": COMP, "env": "COMPETITORS"}, "csv_columns": ["event_type", "company", "ticker", "form", "items", "sec_accepted", "what_the_filing_says", "cash_per_share", "termination_fee_usd", "filing_url"]})
# 04 ---------------------------------------------------------------
a, url, title, price = STORE["saver"]
wh = {"parameters": {"httpMethod": "POST", "path": "verify-tables", "responseMode": "responseNode", "options": {}}, "id": nid(), "name": "Webhook: tables from your document parser", "type": "n8n-nodes-base.webhook", "typeVersion": 2, "position": [0, 0], "webhookId": nid()}
http = http_node("AI Token Saver (Apify)", a, "={{ JSON.stringify({ check: 'table', tables: $json.body.tables, max_items: 100 }) }}", 260, 0)
sw = {"parameters": {"rules": {"values": [{"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose"}, "conditions": [{"id": nid(), "leftValue": "={{ $json.status }}", "rightValue": "holds", "operator": {"type": "string", "operation": "equals"}}], "combinator": "and"}, "renameOutput": True, "outputKey": "verified, no model needed"}, {"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose"}, "conditions": [{"id": nid(), "leftValue": "={{ $json.status }}", "rightValue": "holds", "operator": {"type": "string", "operation": "notEquals"}}], "combinator": "and"}, "renameOutput": True, "outputKey": "breaks or abstains: send to your model"}]}, "options": {}}, "id": nid(), "name": "Did the arithmetic hold?", "type": "n8n-nodes-base.switch", "typeVersion": 3.2, "position": [520, 0]}
model = {"parameters": {"method": "POST", "url": "https://REPLACE_WITH_YOUR_MODEL_ENDPOINT", "sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify({ table: $json.input_name, what_broke: $json.result }) }}", "options": {}}, "id": nid(), "name": "Your model (only the rows code could not settle)", "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": [780, 200]}
resp = {"parameters": {"respondWith": "allIncomingItems", "options": {}}, "id": nid(), "name": "Respond", "type": "n8n-nodes-base.respondToWebhook", "typeVersion": 1.1, "position": [1040, 0]}
nodes = [wh, http, sw, model, resp]
conn = {wh["name"]: {"main": [[{"node": http["name"], "type": "main", "index": 0}]]}, http["name"]: {"main": [[{"node": sw["name"], "type": "main", "index": 0}]]},
        sw["name"]: {"main": [[{"node": resp["name"], "type": "main", "index": 0}], [{"node": model["name"], "type": "main", "index": 0}]]}, model["name"]: {"main": [[{"node": resp["name"], "type": "main", "index": 0}]]}}
saver_in = {"check": "table", "tables": "{{1.tables}}", "max_items": 100}
W["04-cut-document-token-costs"] = dict(
    n8n=n8n("Reduce AI document-processing token costs (verify numbers first, Apify)", nodes, conn, NOTE.format(title=title, url=url, price=price, extra="POST {\"tables\":[{\"name\":\"...\",\"columns\":[[...],[...]]}]} from your parser to the webhook. Tables whose arithmetic holds go back verified with zero model tokens; only tables that break or abstain reach your model. In the House's controlled run this order used 62% fewer tokens for the same accuracy (one run of 30 questions).")),
    make=make("Reduce AI document-processing token costs (verify numbers first, Apify)", [{"id": 1, "module": "gateway:CustomWebHook", "version": 1, "parameters": {"hook": None, "maxResults": 1}, "mapper": {}, "metadata": {"designer": {"x": 0, "y": 0}, "restore": {"parameters": {"hook": {"label": "tables-from-parser"}}}, "parameters": [{"name": "hook", "type": "hook:gateway-webhook", "label": "Webhook", "required": True}]}}, mk_http(2, a, json.dumps(saver_in).replace('"{{1.tables}}"', "{{1.tables}}"), x=300), {"id": 3, "module": "gateway:WebhookRespond", "version": 1, "parameters": {}, "mapper": {"status": "200", "body": "{{2.data}}", "headers": []}, "metadata": {"designer": {"x": 600, "y": 0}, "expect": [{"name": "status", "type": "uinteger", "label": "Status", "required": True}, {"name": "body", "type": "any", "label": "Body"}, {"name": "headers", "type": "array", "label": "Custom headers"}]}}], instant=True, note="Instant scenario: your document parser posts {tables:[...]} to the webhook; the response carries status holds/breaks/abstains per table. Route only non-holding tables to your model. Set APIFY_TOKEN. " + price),
    gha=gha("Verify numbers before the model (Token Saver)", "0 6 * * 1-5", "04-cut-document-token-costs"),
    config={"actor": a, "store": url, "title": title, "price": price, "input_file": "actor-input.json", "csv_columns": ["check", "input_name", "status", "model_calls", "caution", "checked_at"]})
# 05 ---------------------------------------------------------------
a, url, title, price = STORE["leads"]
inp = {"days": 1, "new_only": True, "min_revenue_usd": 1000000000, "max_items": 300}
n = [cron_node("0 12 * * 1-5"), http_node("New Executive Leads, revenue ≥ $1B (Apify)", a, body(inp), 260, 0),
     sheets_node("Append to Leads sheet", "append", "Leads", 520, 0),
     slack_node("Tell the sales channel", "=*{{ $json.company }}* ({{ $json.ticker }}, {{ $json.sector }}, revenue {{ $json.revenue_usd }}, {{ $json.city }} {{ $json.state }}): {{ $json.what_the_filing_says }}\n<{{ $json.filing_url }}|SEC filing> · <{{ $json.company_card }}|company card>", 780, 0, "#sales-leads")]
W["05-billion-dollar-sales-opportunities"] = dict(
    n8n=n8n("New sales opportunities at billion-dollar companies (SEC 8-K, Apify)", n, chain(n), NOTE.format(title=title, url=url, price=price, extra="12:00 UTC weekdays, new_only=true, min_revenue_usd=1e9: every officer or director change at a company with at least $1B revenue in its own 10-K, appended to a Leads sheet and posted to Slack. Add sectors: [\"Software\"] or exchanges to the input to narrow it.")),
    make=make("New sales opportunities at billion-dollar companies (SEC 8-K, Apify)", [mk_http(1, a, json.dumps(inp)), mk_iter(2, 1), mk_sheet_add(3, {"0": "{{2.company}}", "1": "{{2.ticker}}", "2": "{{2.sector}}", "3": "{{2.revenue_usd}}", "4": "{{2.state}}", "5": "{{2.sec_accepted}}", "6": "{{2.people_named}}", "7": "{{2.what_the_filing_says}}", "8": "{{2.filing_url}}"})], note="Schedule every weekday at 12:00 UTC. Sheet columns: company, ticker, sector, revenue_usd, state, sec_accepted, people_named, what_the_filing_says, filing_url. Set APIFY_TOKEN. " + price),
    gha=gha("New sales opportunities at billion-dollar companies", "0 12 * * 1-5", "05-billion-dollar-sales-opportunities"),
    config={"actor": a, "store": url, "title": title, "price": price, "input": inp, "csv_columns": ["company", "ticker", "sector", "revenue_usd", "city", "state", "sec_accepted", "people_named", "what_the_filing_says", "filing_url", "company_card"]})
# 06 ---------------------------------------------------------------
a, url, title, price = STORE["fin"]
read = sheets_node("Read Watchlist (column: ticker)", "read", "Watchlist", 260, 0)
agg = {"parameters": {"aggregate": "aggregateIndividualFields", "fieldsToAggregate": {"fieldToAggregate": [{"fieldToAggregate": "ticker", "renameField": True, "outputFieldName": "companies"}]}, "options": {}}, "id": nid(), "name": "All tickers in one list", "type": "n8n-nodes-base.aggregate", "typeVersion": 1, "position": [520, 0]}
http = http_node("Company Financial Data API (Apify)", a, "={{ JSON.stringify({ mode: 'company_financials', companies: $json.companies, include_filings: false, include_peers: false, new_only: false, max_items: 200 }) }}", 780, 0)
upd = sheets_node("Update Financials sheet (match on ticker)", "appendOrUpdate", "Financials", 1040, 0, matching=["ticker"])
n = [cron_node("0 14 * * 1"), read, agg, http, upd]
W["06-company-financials-to-google-sheets"] = dict(
    n8n=n8n("Update company financials in Google Sheets (SEC filings, Apify)", n, chain(n), NOTE.format(title=title, url=url, price=price, extra="Mondays 14:00 UTC: reads tickers from a Watchlist sheet, fetches 60 metrics per company from its own SEC filings, and updates a Financials sheet matched on ticker (new tickers are appended). Set new_only to true to pay only for companies with new filings.")),
    make=make("Update company financials in Google Sheets (SEC filings, Apify)", [mk_http(1, a, json.dumps({"mode": "company_financials", "companies": ["NVDA", "AMD", "INTC", "TSM", "AVGO"], "include_filings": False, "include_peers": False, "new_only": False, "max_items": 200})), mk_iter(2, 1), mk_sheet_add(3, {"0": "{{2.ticker}}", "1": "{{2.company}}", "2": "{{2.fiscal_year_end}}", "3": "{{2.revenue_usd}}", "4": "{{2.revenue_growth_1y_pct}}", "5": "{{2.operating_margin_pct}}", "6": "{{2.net_margin_pct}}", "7": "{{2.free_cash_flow_usd}}", "8": "{{2.cash_usd}}", "9": "{{2.total_debt_usd}}", "10": "{{2.return_on_equity_pct}}", "11": "{{2.health_warning_signs}}", "12": "{{2.company_card}}"})], note="Schedule weekly. Edit the companies list in module 1 (or read it from a sheet with a Google Sheets 'Get range values' module and an Array aggregator before module 1). Set APIFY_TOKEN. " + price),
    gha=gha("Update company financials (CSV in the repository)", "0 14 * * 1", "06-company-financials-to-google-sheets"),
    config={"actor": a, "store": url, "title": title, "price": price, "input_file": "actor-input.json", "csv_columns": ["ticker", "company", "fiscal_year_end", "revenue_usd", "revenue_growth_1y_pct", "operating_margin_pct", "net_margin_pct", "free_cash_flow_usd", "cash_usd", "total_debt_usd", "current_ratio", "return_on_equity_pct", "payout_ratio_pct", "health_warning_signs", "growth_profile_plain", "company_card"]})

for folder, w in W.items():
    d = os.path.join(ROOT, folder)
    json.dump(w["n8n"], open(os.path.join(d, "n8n.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    json.dump(w["make"], open(os.path.join(d, "make.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    open(os.path.join(d, "github-action.yml"), "w", encoding="utf-8", newline="\n").write(w["gha"])
    json.dump(w["config"], open(os.path.join(d, "config.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print("wrote", folder)
