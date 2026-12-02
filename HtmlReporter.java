import java.awt.Desktop;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Map;

/**
 * Builds a single self-contained dashboard.html (works offline) from template.html
 * and the report data, then opens it in the default browser.
 */
public class HtmlReporter {

    public static Path writeDashboard(Map<String, Object> report, boolean openBrowser) throws IOException {
        Path templatePath = Paths.get("template.html");
        if (!Files.exists(templatePath)) {
            throw new IOException("template.html not found. Run the program from the project folder.");
        }
        String template = new String(Files.readAllBytes(templatePath), StandardCharsets.UTF_8);
        String json = Json.write(report).replace("</", "<\\/");
        String html = template.replace("__REPORT_JSON__", json);

        Path out = Paths.get("dashboard.html").toAbsolutePath();
        Files.write(out, html.getBytes(StandardCharsets.UTF_8));

        if (openBrowser && System.getenv("FINOPS_NO_BROWSER") == null) {
            try {
                if (Desktop.isDesktopSupported() && Desktop.getDesktop().isSupported(Desktop.Action.BROWSE)) {
                    Desktop.getDesktop().browse(out.toUri());
                }
            } catch (Exception e) {
                System.out.println("Could not open the browser automatically. Open this file yourself: " + out);
            }
        }
        return out;
    }
}
