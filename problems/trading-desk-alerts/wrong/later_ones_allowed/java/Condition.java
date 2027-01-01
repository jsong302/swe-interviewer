import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** A condition with its latest value, and everything that depends on it. */
class Condition {
    enum Truth {
        TRUE,
        FALSE,
        UNKNOWN;

        static Truth of(boolean value) {
            return value ? TRUE : FALSE;
        }

        Truth opposite() {
            return switch (this) {
                case TRUE -> FALSE;
                case FALSE -> TRUE;
                case UNKNOWN -> UNKNOWN;
            };
        }
    }

    /** In the order added. */
    final int number;
    /** The conditions that name this one, and how many times each of them does. */
    final Map<Condition, Integer> usedBy = new HashMap<>();
    final List<Alert> alerts = new ArrayList<>();
    private Form form;
    private Truth value;

    Condition(int number, Form form) {
        this.number = number;
        this.form = form;
        value = form.value();
        form.attach(this);
    }

    java.util.Collection<Condition> parts() {
        return form.parts();
    }

    Truth value() {
        return value;
    }

    /** Takes another form. The value is still that of the old one. */
    void replace(Form form) {
        this.form.detach(this);
        this.form = form;
        form.attach(this);
    }

    void partChanged(Truth before, Truth now, int times) {
        form.partChanged(before, now, times);
    }

    /** Works out the value again, and returns whether it is another one. */
    boolean update() {
        Truth before = value;
        value = form.value();
        return value != before;
    }
}
