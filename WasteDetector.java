import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Waste Detector: finds orphaned cloud resources that cost money but give no value.
 *  - Unattached managed disks
 *  - Old snapshots (older than 30 days)
 *  - Unassociated public IPs
 * Right now it reads sample data (demo mode). A real Azure version would call the Azure SDK instead.
 */
public class WasteDetector {

    static final double DISK_PRICE_PER_GB_MONTH = 0.0528;
    static final double SNAPSHOT_PRICE_PER_GB   = 0.05;
    static final double PUBLIC_IP_PRICE_MONTH   = 3.65;
    static final int    SNAPSHOT_MIN_AGE_DAYS   = 30;

    static double round2(double v) {
        return Math.round(v * 100.0) / 100.0;
    }

    private Map<String, Object> section(List<Map<String, Object>> items, double total) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("items", items);
        m.put("count", items.size());
        m.put("total_savings_usd", round2(total));
        return m;
    }

    public Map<String, Object> findUnattachedDisks() {
        List<Map<String, Object>> out = new ArrayList<>();
        double total = 0;
        for (Map<String, Object> d : MockData.disks()) {
            double cost = round2(((Number) d.get("size_gb")).doubleValue() * DISK_PRICE_PER_GB_MONTH);
            Map<String, Object> row = new LinkedHashMap<>(d);
            row.put("monthly_cost_usd", cost);
            out.add(row);
            total += cost;
        }
        return section(out, total);
    }

    public Map<String, Object> findOldSnapshots() {
        List<Map<String, Object>> out = new ArrayList<>();
        double total = 0;
        for (Map<String, Object> s : MockData.snapshots()) {
            if (((Number) s.get("age_days")).intValue() < SNAPSHOT_MIN_AGE_DAYS) continue;
            double cost = round2(((Number) s.get("size_gb")).doubleValue() * SNAPSHOT_PRICE_PER_GB);
            Map<String, Object> row = new LinkedHashMap<>(s);
            row.put("monthly_cost_usd", cost);
            out.add(row);
            total += cost;
        }
        return section(out, total);
    }

    public Map<String, Object> findUnusedPublicIps() {
        List<Map<String, Object>> out = new ArrayList<>();
        double total = 0;
        for (Map<String, Object> ip : MockData.publicIps()) {
            Map<String, Object> row = new LinkedHashMap<>(ip);
            row.put("monthly_cost_usd", PUBLIC_IP_PRICE_MONTH);
            out.add(row);
            total += PUBLIC_IP_PRICE_MONTH;
        }
        return section(out, total);
    }

    public Map<String, Object> runAllChecks() {
        Map<String, Object> disks = findUnattachedDisks();
        Map<String, Object> snaps = findOldSnapshots();
        Map<String, Object> ips   = findUnusedPublicIps();
        double total = (double) disks.get("total_savings_usd")
                     + (double) snaps.get("total_savings_usd")
                     + (double) ips.get("total_savings_usd");

        Map<String, Object> result = new LinkedHashMap<>();
        result.put("unattached_disks", disks);
        result.put("orphan_snapshots", snaps);
        result.put("unassociated_pub_ips", ips);
        result.put("total_savings_usd", round2(total));
        return result;
    }
}
