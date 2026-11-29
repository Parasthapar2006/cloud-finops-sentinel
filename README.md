# Cloud FinOps Sentinel

Serverless cloud financial management bot that automatically detects and eliminates cloud waste across Azure and AWS.

## Features
- Detects unattached managed disks, orphan snapshots, idle public IPs
- VM rightsizing recommendations via Azure Monitor metrics
- Auto-schedules non-prod workloads to save costs off-hours
- Infracost PR gates blocking budget overruns
- Slack/Teams notifications with savings breakdown

## Impact
- Saved **32% cloud OPEX** across 100+ workloads
- Fully automated, zero manual intervention required

## Demo Mode (no Azure account needed)

Runs on built-in sample data, so you only need Python and the `rich` library.

```bash
pip install rich
python main.py --demo
python main.py --demo --json-out report.json   # also save the report
python main.py --demo --dashboard              # open the web dashboard in your browser
```

The dashboard (`dashboard.html`) is a single offline page with summary cards,
savings charts and detail tables, plus a light/dark theme toggle.

## Quick Start (real Azure)

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Azure credentials
python main.py --dry-run
```
