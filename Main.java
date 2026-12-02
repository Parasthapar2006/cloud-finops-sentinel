import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.time.temporal.ChronoUnit;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Cloud FinOps Sentinel (Java version) - main entry point.
 *
 *   java Main --demo                 terminal report using sample data
 *   java Main --demo --dashboard     also create dashboard.html and open it in the browser
 *   java Main --demo --json-out r.json
 */
public class Main {

    public static void main(String[] args) throws IOException {
        boolean demo = false, dashboard = false;
        String jsonOut = null;

        for (int i = 0; i < args.length; i++) {
            switch (args[i]) {
                case "--demo":      demo = true; break;
                case "--dashboard": dashboard = true; break;
                case "--json-out":
                    if (i + 1 >= args.length) { System.err.println("--json-out needs a file name"); System.exit(2); }
                    jsonOut = args[++i];
                    break;
                case "--help":
                case "-h":
                    usage();
                    return;
                default:
                    System.err.println("Unknown option: " + args[i]);
                    usage();
                    System.exit(2);
            }
        }

        if (!demo) {
            System.out.println("Only demo mode is available in the Java version right now.");
            System.out.println("Run:  java Main --demo");
            System.out.println("(Real Azure scanning would need the Azure SDK for Java.)");
            return;
        }

        Map<String, Object> report = new LinkedHashMap<>();
        report.put("timestamp", OffsetDateTime.now(ZoneOffset.UTC).truncatedTo(ChronoUnit.SECONDS).toString());
        report.put("demo", true);
        report.put("dry_run", true);

        // 1. Waste detection
        Map<String, Object> waste = new WasteDetector().runAllChecks();
        report.put("waste", waste);

        // 2. Rightsizing
        List<Map<String, Object>> sizing = new RightsizingEngine().analyzeAll();
        report.put("rightsizing", sizing);

        // 3. Total
        double total = (double) waste.get("total_savings_usd");
        for (Map<String, Object> r : sizing) total += ((Number) r.get("monthly_savings_usd")).doubleValue();
        report.put("total_monthly_savings_usd", WasteDetector.round2(total));

        System.out.println("=== Cloud FinOps Sentinel Starting (Java, DEMO mode) ===");
        System.out.println();
        ConsoleReporter.print(report);

        if (jsonOut != null) {
            Path p = Paths.get(jsonOut);
            Files.write(p, Json.write(report).getBytes(StandardCharsets.UTF_8));
            System.out.println("Report saved to " + p.toAbsolutePath());
        }

        if (dashboard) {
            Path out = HtmlReporter.writeDashboard(report, true);
            System.out.println("Dashboard saved to " + out + " (opening in browser)");
        }
    }

    private static void usage() {
        System.out.println("Usage: java Main --demo [--dashboard] [--json-out FILE]");
    }
}
