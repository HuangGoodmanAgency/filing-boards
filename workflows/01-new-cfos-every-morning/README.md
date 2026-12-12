# Automatically find newly appointed CFOs every morning

Every weekday at 14:00 UTC it reads two days of officer changes, keeps the CFO lines and drops filings already posted. The filing's own sentence, which names the title, arrives at the 13:15 UTC rebuild of the next business day; that is why the run comes after it. About 30 changes a day, roughly $0.15 a day.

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
node shared/run-actor.mjs 01-new-cfos-every-morning --dry           # show the request, send nothing
node shared/run-actor.mjs 01-new-cfos-every-morning --local-sample  # filter the sample, charge nothing
APIFY_TOKEN=... node shared/run-actor.mjs 01-new-cfos-every-morning  # real run, billed per row
```
