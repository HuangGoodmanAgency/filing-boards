# Reduce AI document-processing token costs

Your parser posts tables to a webhook. Tables whose arithmetic holds come back verified with zero model tokens; only tables that break or abstain go to your model. In one controlled run of 30 questions this order used 62% fewer tokens for the same accuracy. Send numbers only: a text label column is rejected.

**Runs on:** [AI Token Saver — 62% Fewer Tokens in Testing](https://apify.com/pops4/verify-numbers-tables-and-paper-claims), $0.01 per check. The buyer pays no platform cost; each run adds a start event of $0.00005.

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
node shared/run-actor.mjs 04-cut-document-token-costs --dry           # show the request, send nothing
node shared/run-actor.mjs 04-cut-document-token-costs --local-sample  # filter the sample, charge nothing
APIFY_TOKEN=... node shared/run-actor.mjs 04-cut-document-token-costs  # real run, billed per row
```
