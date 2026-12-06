# Automatically update company financials in Google Sheets

Mondays at 14:00 UTC it reads tickers from a Watchlist sheet and updates a Financials sheet, matched on ticker, with 60 metrics from each company's own SEC filings.

**Runs on:** [Company Financial Data API — 60 Metrics, One Search](https://apify.com/pops4/sec-filings-company-financials), $0.004 per company. The buyer pays no platform cost; each run adds a start event of $0.00005.

## Files

| File | Use |
|---|---|
| n8n.json | n8n: Workflows > Import from file. Add an HTTP Header Auth credential named "Apify API token": name Authorization, value Bearer plus your Apify token. |
| make.json | Make: Create scenario > Import blueprint. Set the scenario variable APIFY_TOKEN. |
| github-action.yml | GitHub Actions: copy to .github/workflows/, add the secret APIFY_TOKEN; each run commits output.csv. |
| actor-input.json, config.json | The Actor input and the columns written by shared/run-actor.mjs. |
| sample-output.json | Rows from a local test run on 6 Dec 2026. |

## Run from any scheduler

```
node shared/run-actor.mjs 06-company-financials-to-google-sheets --dry           # show the request, send nothing
node shared/run-actor.mjs 06-company-financials-to-google-sheets --local-sample  # filter the sample, charge nothing
APIFY_TOKEN=... node shared/run-actor.mjs 06-company-financials-to-google-sheets  # real run, billed per row
```
