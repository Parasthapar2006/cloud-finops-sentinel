# Cloud FinOps Sentinel (Java version)

Finds wasted cloud resources (unattached disks, old snapshots, unused public IPs)
and VMs with very low CPU, then shows how much money can be saved.
Runs on built-in sample data, so no Azure account is needed.

## Requirements
JDK 11 or newer (check with `javac -version`). No other libraries.

## Run (Windows cmd, inside this folder)
```
javac *.java
java Main --demo
java Main --demo --dashboard
java Main --demo --json-out report.json
```

## Files
| File | Job |
|---|---|
| Main.java | Entry point, reads options, runs everything |
| MockData.java | Sample disks, snapshots, IPs and VMs |
| WasteDetector.java | Finds waste and calculates monthly cost |
| RightsizingEngine.java | Finds VMs under 10% CPU |
| ConsoleReporter.java | Prints tables in the terminal |
| HtmlReporter.java | Creates dashboard.html and opens it |
| Json.java | Small JSON writer |
| template.html | Dashboard page layout |

Cost = size in GB x price per GB (example: 512 GB x $0.0528 = $27.03 per month).
Prices are estimates.

Based on the open-source project shashank021988/cloud-finops-sentinel (Python).
