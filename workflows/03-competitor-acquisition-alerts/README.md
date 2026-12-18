# Receive alerts when competitors announce acquisitions

Hourly in EDGAR hours. Replace the competitor names in the filter. Completed acquisitions and material agreements arrive within minutes of the SEC accepting the filing; detailed deal terms follow on their own daily schedule.

**Runs on:** [M&A & IPO Deal Tracker — New Deals & Financial Terms](https://apify.com/pops4/sec-deal-events-ipo-mergers-agreements), $0.005 per event, $0.02 per deal-terms row. The buyer pays no platform cost; each run adds a start event of $0.00005.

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
node shared/run-actor.mjs 03-competitor-acquisition-alerts --dry           # show the request, send nothing
node shared/run-actor.mjs 03-competitor-acquisition-alerts --local-sample  # filter the sample, charge nothing
APIFY_TOKEN=... node shared/run-actor.mjs 03-competitor-acquisition-alerts  # real run, billed per row
```
