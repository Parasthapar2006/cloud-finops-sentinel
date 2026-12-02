import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Rightsizing Engine: finds VMs that use very little CPU and recommends a smaller size.
 * Rule: average CPU below 10% over 7 days means "downsize candidate".
 */
public class RightsizingEngine {

    static final double CPU_THRESHOLD_PCT = 10.0;
    static final double DOWNSIZE_SAVING_PER_VM_MONTH = 85.0;   // example estimate

    public List<Map<String, Object>> analyzeAll() {
        List<Map<String, Object>> candidates = new ArrayList<>();
        for (Map<String, Object> vm : MockData.vms()) {
            double cpu = ((Number) vm.get("avg_cpu_7d_pct")).doubleValue();
            if (cpu < CPU_THRESHOLD_PCT) {
                Map<String, Object> row = new LinkedHashMap<>(vm);
                row.put("recommendation", "Downsize one tier");
                row.put("monthly_savings_usd", DOWNSIZE_SAVING_PER_VM_MONTH);
                candidates.add(row);
            }
        }
        return candidates;
    }
}
