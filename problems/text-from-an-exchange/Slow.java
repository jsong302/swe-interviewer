// stage: 1
// Cuts what has been read off the front of the text.
import java.util.*;
import java.util.regex.*;

class TextFromAnExchange {
    private static final Pattern HEADER = Pattern.compile("8=X1\\|9=(\\d{1,4})\\|");

    static List<String> decode(String text) {
        List<String> lines = new ArrayList<>();
        while (text.contains("8=X1|")) {
            text = text.substring(text.indexOf("8=X1|"));
            Matcher header = HEADER.matcher(text);
            if (header.lookingAt()) {
                int end = header.end() + Integer.parseInt(header.group(1));
                if (end + 7 <= text.length() && text.substring(end, end + 7).matches("10=\\d{3}\\|")
                        && text.substring(0, end).chars().sum() % 256 == Integer.parseInt(text.substring(end + 3, end + 6))) {
                    lines.add(describe(text.substring(header.end(), end)));
                    text = text.substring(end + 7);
                    continue;
                }
            }
            text = text.substring(1);
        }
        return lines;
    }

    static String describe(String body) {
        String line = "", price = null, size = "-";
        for (String field : body.split("\\|")) {
            String[] parts = field.split("=", 2);
            if (parts[0].equals("55")) line = parts[1];
            if (parts[0].equals("269")) {
                if (price != null) line += " " + price + " " + size;
                line += " " + parts[1];
                size = "-";
            }
            if (parts[0].equals("270")) price = parts[1];
            if (parts[0].equals("271")) size = parts[1];
        }
        return price == null ? line : line + " " + price + " " + size;
    }
}
