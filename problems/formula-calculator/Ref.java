import java.util.*;

class Calculator {
    private enum Kind { NUMBER, NAME, SIGN, ADD, SUBTRACT, MULTIPLY, DIVIDE, OPEN }

    /** One piece of work. An operator comes after its operands. */
    private record Step(Kind kind, long number, String name) {
        static Step of(Kind kind) { return new Step(kind, 0, null); }

        int priority() {
            return switch (kind) {
                case ADD, SUBTRACT -> 1;
                case MULTIPLY, DIVIDE -> 2;
                case SIGN -> 3;
                default -> 0;
            };
        }
    }

    private final Map<String, List<Step>> steps = new HashMap<>();
    /** Name -> value, or null. Only for names worked out since their last change. */
    private final Map<String, Long> values = new HashMap<>();
    private final Map<String, Set<String>> users = new HashMap<>(); // name -> names whose value was worked out from it

    Long evaluate(String text) { return run(stepsOf(text), null); }

    void define(String name, String text) {
        forget(name);
        for (Step old : steps.getOrDefault(name, List.of())) {
            if (users.containsKey(old.name)) users.get(old.name).remove(name);
        }
        steps.put(name, stepsOf(text));
    }

    /** Drops the value of this name and every value that was worked out from it. */
    private void forget(String name) {
        Deque<String> waiting = new ArrayDeque<>(List.of(name));
        while (!waiting.isEmpty()) {
            String next = waiting.pop();
            if (!values.containsKey(next)) continue; // the values that use it are gone already
            values.remove(next);
            Set<String> affected = users.remove(next);
            if (affected != null) waiting.addAll(affected);
        }
    }

    private Long valueOf(String name) {
        if (!values.containsKey(name)) {
            values.put(name, null); // what a name sees if it leads back to itself, or was never defined
            if (steps.containsKey(name)) values.put(name, run(steps.get(name), name));
        }
        return values.get(name);
    }

    /** The value of these steps. `user` is the name they belong to, or null. */
    private Long run(List<Step> work, String user) {
        Deque<Optional<Long>> stack = new ArrayDeque<>();
        for (Step step : work) {
            switch (step.kind) {
                case NUMBER -> stack.push(Optional.of(step.number));
                case NAME -> {
                    if (user != null) users.computeIfAbsent(step.name, used -> new HashSet<>()).add(user);
                    stack.push(Optional.ofNullable(valueOf(step.name)));
                }
                case SIGN -> stack.push(stack.pop().map(value -> -value));
                default -> {
                    Optional<Long> right = stack.pop(), left = stack.pop();
                    stack.push(left.flatMap(a -> right.flatMap(b -> apply(step.kind, a, b))));
                }
            }
        }
        return stack.pop().orElse(null);
    }

    private static Optional<Long> apply(Kind kind, long a, long b) {
        return switch (kind) {
            case ADD -> Optional.of(a + b);
            case SUBTRACT -> Optional.of(a - b);
            case MULTIPLY -> Optional.of(a * b);
            case DIVIDE -> b == 0 ? Optional.empty() : Optional.of(a / b);
            default -> throw new IllegalStateException("Not an operator: " + kind);
        };
    }

    private static List<Step> stepsOf(String text) {
        List<Step> result = new ArrayList<>();
        Deque<Step> waiting = new ArrayDeque<>(); // operators and open brackets
        boolean valueNext = true;
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (Character.isLetterOrDigit(c)) {
                int from = i;
                while (i + 1 < text.length() && Character.isLetterOrDigit(text.charAt(i + 1))) i++;
                String word = text.substring(from, i + 1);
                if (Character.isDigit(c)) result.add(new Step(Kind.NUMBER, Long.parseLong(word), null));
                else result.add(new Step(Kind.NAME, 0, word));
                valueNext = false;
            } else if (c == '(') {
                waiting.push(Step.of(Kind.OPEN));
            } else if (c == ')') {
                while (waiting.peek().kind != Kind.OPEN) result.add(waiting.pop());
                waiting.pop();
            } else if (c != ' ' && valueNext) {
                if (c == '-') waiting.push(Step.of(Kind.SIGN));
            } else if (c != ' ') {
                Step operator = Step.of(switch (c) {
                    case '+' -> Kind.ADD;
                    case '-' -> Kind.SUBTRACT;
                    case '*' -> Kind.MULTIPLY;
                    default -> Kind.DIVIDE;
                });
                // An open bracket has priority 0, so nothing in front of it is taken.
                while (!waiting.isEmpty() && waiting.peek().priority() >= operator.priority()) result.add(waiting.pop());
                waiting.push(operator);
                valueNext = true;
            }
        }
        while (!waiting.isEmpty()) result.add(waiting.pop());
        return result;
    }
}
