import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Demo mode: sample Azure data so the project runs WITHOUT an Azure account.
 * Same field names as the real analyzers would return.
 */
public class MockData {

    /** Build a map from alternating key, value arguments. */
    static Map<String, Object> item(Object... kv) {
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i < kv.length; i += 2) m.put((String) kv[i], kv[i + 1]);
        return m;
    }

    public static List<Map<String, Object>> disks() {
        List<Map<String, Object>> l = new ArrayList<>();
        l.add(item("name", "old-db-backup-disk",  "resource_group", "rg-prod",    "size_gb", 512, "sku", "Premium_LRS"));
        l.add(item("name", "test-vm-osdisk",      "resource_group", "rg-dev",     "size_gb", 128, "sku", "StandardSSD_LRS"));
        l.add(item("name", "migration-temp-disk", "resource_group", "rg-staging", "size_gb", 256, "sku", "Premium_LRS"));
        return l;
    }

    public static List<Map<String, Object>> snapshots() {
        List<Map<String, Object>> l = new ArrayList<>();
        l.add(item("name", "snap-webserver-jan",     "age_days", 210, "size_gb", 128));
        l.add(item("name", "snap-db-before-upgrade", "age_days", 95,  "size_gb", 512));
        l.add(item("name", "snap-dev-test",          "age_days", 45,  "size_gb", 64));
        return l;
    }

    public static List<Map<String, Object>> publicIps() {
        List<Map<String, Object>> l = new ArrayList<>();
        l.add(item("name", "pip-old-loadbalancer", "resource_group", "rg-prod", "sku", "Standard"));
        l.add(item("name", "pip-test-vm",          "resource_group", "rg-dev",  "sku", "Basic"));
        return l;
    }

    public static List<Map<String, Object>> vms() {
        List<Map<String, Object>> l = new ArrayList<>();
        l.add(item("vm_name", "vm-reporting-01", "resource_group", "rg-prod", "current_size", "Standard_D8s_v3", "avg_cpu_7d_pct", 4.2));
        l.add(item("vm_name", "vm-dev-jenkins",  "resource_group", "rg-dev",  "current_size", "Standard_D4s_v3", "avg_cpu_7d_pct", 7.8));
        l.add(item("vm_name", "vm-web-frontend", "resource_group", "rg-prod", "current_size", "Standard_D2s_v3", "avg_cpu_7d_pct", 46.5));
        return l;
    }
}
