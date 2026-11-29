#!/usr/bin/env python3
"""
Cloud FinOps Sentinel - Main Entry Point
Orchestrates waste detection, rightsizing, and reporting.

Run without Azure (sample data):   python main.py --demo
Run on real Azure (safe, no delete): python main.py --dry-run
"""

import argparse
import json
import logging
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("finops-sentinel")


def main():
    parser = argparse.ArgumentParser(description="Cloud FinOps Sentinel")
    parser.add_argument("--demo", action="store_true", help="Use sample data (no Azure account needed)")
    parser.add_argument("--subscription-id", default=None, help="Azure Subscription ID")
    parser.add_argument("--dry-run", action="store_true", help="Report only, do not delete")
    parser.add_argument("--slack-webhook", default=None, help="Slack webhook URL")
    parser.add_argument("--json-out", default=None, help="Save the report to a JSON file")
    parser.add_argument("--dashboard", action="store_true", help="Create dashboard.html and open it in the browser")
    args = parser.parse_args()

    if args.demo:
        # Demo never touches Azure, so nothing can be deleted
        from demo.mock_data import DemoWasteDetector as WasteDetector
        from demo.mock_data import DemoRightsizingEngine as RightsizingEngine
        args.dry_run = True
    else:
        # Azure libraries are imported only for real runs
        from analyzers.waste_detector import WasteDetector
        from analyzers.rightsizing import RightsizingEngine

    log.info("=== Cloud FinOps Sentinel Starting ===")
    if args.demo:
        log.info("Mode: DEMO (sample data, no Azure)")
    else:
        log.info(f"Mode: {'DRY RUN' if args.dry_run else 'LIVE - WILL DELETE WASTE'}")

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "demo": args.demo,
        "dry_run": args.dry_run,
        "waste": {},
        "rightsizing": [],
        "total_monthly_savings_usd": 0.0,
    }

    # 1. Waste Detection
    detector = WasteDetector(subscription_id=args.subscription_id, dry_run=args.dry_run)
    waste_results = detector.run_all_checks()
    report["waste"] = waste_results
    report["total_monthly_savings_usd"] += waste_results.get("total_savings_usd", 0)

    # 2. Rightsizing
    rightsizer = RightsizingEngine(subscription_id=args.subscription_id)
    sizing_results = rightsizer.analyze_all()
    report["rightsizing"] = sizing_results
    report["total_monthly_savings_usd"] += sum(r.get("monthly_savings_usd", 0) for r in sizing_results)
    report["total_monthly_savings_usd"] = round(report["total_monthly_savings_usd"], 2)

    log.info(f"Total estimated monthly savings: ${report['total_monthly_savings_usd']:.2f}")

    # 3. Report
    try:
        from reporters.console_reporter import print_report
        print_report(report)
    except ImportError:
        print(json.dumps(report, indent=2))

    if args.json_out:
        with open(args.json_out, "w") as f:
            json.dump(report, f, indent=2)
        log.info(f"Report saved to {args.json_out}")

    if args.dashboard:
        from reporters.html_reporter import write_dashboard
        path = write_dashboard(report)
        log.info(f"Dashboard saved to {path} (opening in browser)")

    if args.slack_webhook:
        from reporters.slack_reporter import SlackReporter
        SlackReporter(webhook_url=args.slack_webhook).send_report(report)

    return report


if __name__ == "__main__":
    main()
