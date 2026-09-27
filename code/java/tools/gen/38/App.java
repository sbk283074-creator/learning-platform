import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import javax.xml.parsers.DocumentBuilderFactory;

public class App {
    public static void main(String[] args) throws Exception {
        String xml = "<bulletin><name>bulletin</name></bulletin>";
        DocumentBuilderFactory factory = DocumentBuilderFactory.newInstance();
        factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);
        var doc = factory.newDocumentBuilder()
                .parse(new ByteArrayInputStream(xml.getBytes(StandardCharsets.UTF_8)));
        System.out.println("service  : "
                + doc.getElementsByTagName("name").item(0).getTextContent());
        System.out.println("build    : " + Version.build());
        System.out.println("args     : " + args.length);
    }
}
