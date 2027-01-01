# Monitor every company in my portfolio

Put your holdings in the companies list. With new_only on, each weekday run returns and charges only companies whose newest SEC filing changed, with revenue, margins, cash flow and warning signs.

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
node shared/run-actor.mjs 02-portfolio-monitor --dry           # show the request, send nothing
node shared/run-actor.mjs 02-portfolio-monitor --local-sample  # filter the sample, charge nothing
APIFY_TOKEN=... node shared/run-actor.mjs 02-portfolio-monitor  # real run, billed per row
```
