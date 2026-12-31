// stage: 1
// Tries every live rule for every question.
import java.util.*;

class DeskForEachSymbol {
    record Rule(String start, boolean star, String desk) {}

    static List<String> desks(List<String> lines) {
        Map<String, Rule> live = new LinkedHashMap<>();
        List<String> answers = new ArrayList<>();
        for (String line : lines) {
            String[] words = line.split(" ");
            if (words[0].equals("ADD")) {
                boolean star = words[2].endsWith("*");
                live.put(words[1], new Rule(star ? words[2].substring(0, words[2].length() - 1) : words[2], star, words[3]));
            } else if (words[0].equals("REMOVE")) {
                live.remove(words[1]);
            } else {
                int best = -1;
                String answer = "-";
                for (Rule rule : live.values()) {
                    if (rule.star() ? !words[1].startsWith(rule.start()) : !words[1].equals(rule.start())) continue;
                    int rank = rule.star() ? rule.start().length() : 1000;
                    if (rank >= best) { best = rank; answer = rule.desk(); }
                }
                answers.add(answer);
            }
        }
        return answers;
    }
}
