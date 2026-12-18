# Find new sales opportunities at billion-dollar companies

Every weekday at 12:00 UTC: each officer or director change at a company with at least $1B revenue in its own 10-K, appended to a Leads sheet and posted to Slack.

**Runs on:** [New Executive Leads — CEO, CFO & CMO Job Changes](https://apify.com/pops4/sec-executive-appointments-and-departures), $0.005 per change. The buyer pays no platform cost; each run adds a start event of $0.00005.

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
node shared/run-actor.mjs 05-billion-dollar-sales-opportunities --dry           # show the request, send nothing
node shared/run-actor.mjs 05-billion-dollar-sales-opportunities --local-sample  # filter the sample, charge nothing
APIFY_TOKEN=... node shared/run-actor.mjs 05-billion-dollar-sales-opportunities  # real run, billed per row
```
