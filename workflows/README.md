# Ready-made automations for the POPS4 Apify Actors

Six schedules that turn SEC filings and number checks into a morning list, an alert or a sheet. Each folder has an n8n export, a Make blueprint, a GitHub Actions file and a README.

| Automation | Actor | Price |
|---|---|---|
| [Automatically find newly appointed CFOs every morning](01-new-cfos-every-morning/README.md) | New Executive Leads — CEO, CFO & CMO Job Changes | $0.005 per change |
| [Monitor every company in my portfolio](02-portfolio-monitor/README.md) | Company Financial Data API — 60 Metrics, One Search | $0.004 per company |
| [Receive alerts when competitors announce acquisitions](03-competitor-acquisition-alerts/README.md) | M&A & IPO Deal Tracker — New Deals & Financial Terms | $0.005 per event, $0.02 per deal-terms row |
| [Reduce AI document-processing token costs](04-cut-document-token-costs/README.md) | AI Token Saver — 62% Fewer Tokens in Testing | $0.01 per check |
| [Find new sales opportunities at billion-dollar companies](05-billion-dollar-sales-opportunities/README.md) | New Executive Leads — CEO, CFO & CMO Job Changes | $0.005 per change |
| [Automatically update company financials in Google Sheets](06-company-financials-to-google-sheets/README.md) | Company Financial Data API — 60 Metrics, One Search | $0.004 per company |

Apify Store: https://apify.com/pops4. Data source: SEC EDGAR, served by POPS4 Filing Boards (CC BY 4.0). Contact: info@pops4.com.

Check every export: `python shared/validate.py`. Regenerate after edits: `python shared/build.py`.
