import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/** Prints the report as simple text tables in the terminal. */
public class ConsoleReporter {

    @SuppressWarnings("unchecked")
    public static void print(Map<String, Object> report) {
        Map<String, Object> waste = (Map<String, Object>) report.get("waste");
        String mode = Boolean.TRUE.equals(report.get("demo")) ? "DEMO (sample data)"
                    : Boolean.TRUE.equals(report.get("dry_run")) ? "Dry Run" : "LIVE";

        System.out.println("==================================================");
        System.out.println("  Cloud FinOps Sentinel Report");
        System.out.println("  Mode: " + mode);
        System.out.println("  Time: " + report.get("timestamp"));
        System.out.println("==================================================");
        System.out.println();

        section("Unattached Disks", (Map<String, Object>) waste.get("unattached_disks"),
                new String[]{"name", "resource_group", "size_gb", "sku", "monthly_cost_usd"},
                new String[]{"NAME", "RESOURCE GROUP", "SIZE GB", "SKU", "$/MONTH"});
        section("Old Snapshots", (Map<String, Object>) waste.get("orphan_snapshots"),
                new String[]{"name", "age_days", "size_gb", "monthly_cost_usd"},
                new String[]{"NAME", "AGE DAYS", "SIZE GB", "$/MONTH"});
        section("Unused Public IPs", (Map<String, Object>) waste.get("unassociated_pub_ips"),
                new String[]{"name", "resource_group", "sku", "monthly_cost_usd"},
                new String[]{"NAME", "RESOURCE GROUP", "SKU", "$/MONTH"});

        List<Map<String, Object>> rs = (List<Map<String, Object>>) report.get("rightsizing");
        table("VMs to Downsize (" + rs.size() + ")", rs,
                new String[]{"vm_name", "current_size", "avg_cpu_7d_pct", "recommendation", "monthly_savings_usd"},
                new String[]{"VM", "CURRENT SIZE", "AVG CPU %", "ACTION", "SAVE $/MONTH"});

        double total = ((Number) report.get("total_monthly_savings_usd")).doubleValue();
        System.out.println("--------------------------------------------------");
        System.out.printf("  TOTAL ESTIMATED SAVINGS: $%.2f/month  ($%.2f/year)%n", total, total * 12);
        System.out.println("--------------------------------------------------");
    }

    @SuppressWarnings("unchecked")
    private static void section(String title, Map<String, Object> data, String[] keys, String[] heads) {
        List<Map<String, Object>> items = (List<Map<String, Object>>) data.get("items");
        table(title + " (" + items.size() + ")", items, keys, heads);
    }

    private static void table(String title, List<Map<String, Object>> rows, String[] keys, String[] heads) {
        System.out.println(title);
        int[] w = new int[keys.length];
        List<String[]> cells = new ArrayList<>();
        for (int c = 0; c < keys.length; c++) w[c] = heads[c].length();
        for (Map<String, Object> r : rows) {
            String[] line = new String[keys.length];
            for (int c = 0; c < keys.length; c++) {
                Object v = r.get(keys[c]);
                line[c] = (v instanceof Double) ? String.format("%.2f", (Double) v) : String.valueOf(v);
                w[c] = Math.max(w[c], line[c].length());
            }
            cells.add(line);
        }
        String sep = separator(w);
        System.out.println(sep);
        System.out.println(row(heads, w));
        System.out.println(sep);
        for (String[] line : cells) System.out.println(row(line, w));
        System.out.println(sep);
        System.out.println();
    }

    private static String separator(int[] w) {
        StringBuilder sb = new StringBuilder("+");
        for (int x : w) {
            for (int i = 0; i < x + 2; i++) sb.append('-');
            sb.append('+');
        }
        return sb.toString();
    }

    private static String row(String[] cells, int[] w) {
        StringBuilder sb = new StringBuilder("|");
        for (int c = 0; c < cells.length; c++) {
            sb.append(' ').append(String.format("%-" + w[c] + "s", cells[c])).append(" |");
        }
        return sb.toString();
    }
}
