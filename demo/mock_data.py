"""
Demo mode: sample Azure data so the project runs WITHOUT an Azure account.
Same output format as the real analyzers, so main.py and the reporters work unchanged.
"""

DISK_PRICE_PER_GB_MONTH = 0.0528
SNAPSHOT_PRICE_PER_GB = 0.05
PUBLIC_IP_PRICE_MONTH = 3.65
DOWNSIZE_SAVING_PER_VM_MONTH = 85.0

SAMPLE_DISKS = [
    {"name": "old-db-backup-disk", "resource_group": "rg-prod", "size_gb": 512, "sku": "Premium_LRS"},
    {"name": "test-vm-osdisk", "resource_group": "rg-dev", "size_gb": 128, "sku": "StandardSSD_LRS"},
    {"name": "migration-temp-disk", "resource_group": "rg-staging", "size_gb": 256, "sku": "Premium_LRS"},
]

SAMPLE_SNAPSHOTS = [
    {"name": "snap-webserver-jan", "age_days": 210, "size_gb": 128},
    {"name": "snap-db-before-upgrade", "age_days": 95, "size_gb": 512},
    {"name": "snap-dev-test", "age_days": 45, "size_gb": 64},
]

SAMPLE_PUBLIC_IPS = [
    {"name": "pip-old-loadbalancer", "resource_group": "rg-prod", "sku": "Standard"},
    {"name": "pip-test-vm", "resource_group": "rg-dev", "sku": "Basic"},
]

SAMPLE_VMS = [
    {"vm_name": "vm-reporting-01", "resource_group": "rg-prod", "current_size": "Standard_D8s_v3", "avg_cpu_7d_pct": 4.2},
    {"vm_name": "vm-dev-jenkins", "resource_group": "rg-dev", "current_size": "Standard_D4s_v3", "avg_cpu_7d_pct": 7.8},
    {"vm_name": "vm-web-frontend", "resource_group": "rg-prod", "current_size": "Standard_D2s_v3", "avg_cpu_7d_pct": 46.5},
]


def _section(items, cost_fn):
    out = [dict(i, monthly_cost_usd=round(cost_fn(i), 2)) for i in items]
    total = sum(i["monthly_cost_usd"] for i in out)
    return {"items": out, "count": len(out), "total_savings_usd": round(total, 2)}


class DemoWasteDetector:
    def __init__(self, *args, **kwargs):
        pass

    def run_all_checks(self) -> dict:
        disks = _section(SAMPLE_DISKS, lambda d: d["size_gb"] * DISK_PRICE_PER_GB_MONTH)
        snaps = _section(SAMPLE_SNAPSHOTS, lambda s: s["size_gb"] * SNAPSHOT_PRICE_PER_GB)
        ips = _section(SAMPLE_PUBLIC_IPS, lambda _: PUBLIC_IP_PRICE_MONTH)
        total = disks["total_savings_usd"] + snaps["total_savings_usd"] + ips["total_savings_usd"]
        return {
            "unattached_disks": disks,
            "orphan_snapshots": snaps,
            "unassociated_pub_ips": ips,
            "total_savings_usd": round(total, 2),
        }


class DemoRightsizingEngine:
    CPU_THRESHOLD_PCT = 10.0

    def __init__(self, *args, **kwargs):
        pass

    def analyze_all(self) -> list:
        return [
            dict(vm, recommendation="Downsize one tier", monthly_savings_usd=DOWNSIZE_SAVING_PER_VM_MONTH)
            for vm in SAMPLE_VMS
            if vm["avg_cpu_7d_pct"] < self.CPU_THRESHOLD_PCT
        ]
