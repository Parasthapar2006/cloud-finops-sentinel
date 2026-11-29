"""Prints the FinOps report as colourful tables in the terminal (uses `rich`)."""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


def print_report(report: dict):
    waste = report.get("waste", {})
    mode = "DEMO (sample data)" if report.get("demo") else ("Dry Run" if report.get("dry_run") else "LIVE")
    console.print(Panel.fit(f"[bold cyan]Cloud FinOps Sentinel Report[/]\nMode: {mode}\nTime: {report['timestamp']}"))

    sections = [
        ("Unattached Disks", "unattached_disks", ["name", "resource_group", "size_gb", "sku"]),
        ("Old Snapshots", "orphan_snapshots", ["name", "age_days", "size_gb"]),
        ("Unused Public IPs", "unassociated_pub_ips", ["name", "resource_group", "sku"]),
    ]
    for title, key, cols in sections:
        data = waste.get(key, {})
        table = Table(title=f"{title} ({data.get('count', 0)})", title_justify="left")
        for c in cols:
            table.add_column(c)
        table.add_column("$/month", justify="right", style="red")
        for item in data.get("items", []):
            table.add_row(*[str(item.get(c, "")) for c in cols], f"{item['monthly_cost_usd']:.2f}")
        console.print(table)

    rs = report.get("rightsizing", [])
    table = Table(title=f"VMs to Downsize ({len(rs)})", title_justify="left")
    for c in ["vm_name", "current_size", "avg CPU %", "recommendation"]:
        table.add_column(c)
    table.add_column("save $/month", justify="right", style="green")
    for r in rs:
        table.add_row(r["vm_name"], r["current_size"], str(r["avg_cpu_7d_pct"]), r["recommendation"],
                      f"{r['monthly_savings_usd']:.2f}")
    console.print(table)

    total = report.get("total_monthly_savings_usd", 0)
    console.print(Panel.fit(f"[bold green]Total Estimated Savings: ${total:.2f}/month  (${total * 12:.2f}/year)[/]"))
