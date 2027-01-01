import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Follows one trading desk and records the alerts that fire. */
class AlertDesk {
    private final Market market = new Market();
    private final Map<String, Condition> conditions = new HashMap<>();
    private final Reader reader = new Reader(market, conditions);
    private final Map<String, Alert> alerts = new HashMap<>();
    private final History history = new History();

    boolean addCondition(String name, String text) {
        int number = conditions.size();
        Form form = reader.read(text, number);
        if (form == null || conditions.containsKey(name)) {
            return false;
        }
        conditions.put(name, new Condition(number, form));
        return true;
    }

    boolean change(String condition, String text) {
        Condition found = conditions.get(condition);
        Form form = found == null ? null : reader.read(text, found.number);
        if (form == null) {
            return false;
        }
        found.replace(form);
        look(List.of(found));
        return true;
    }

    boolean addAlert(String name, String when, String again) {
        if (alerts.containsKey(name) || !conditions.containsKey(when) || !conditions.containsKey(again)) {
            return false;
        }
        alerts.put(name, new Alert(name, alerts.size(), conditions.get(when), conditions.get(again)));
        return true;
    }

    void price(String symbol, long price) {
        look(market.set(Market.What.PRICE, symbol, price));
    }

    void noPrice(String symbol) {
        look(market.set(Market.What.PRICE, symbol, null));
    }

    void order(String symbol, long shares) {
        look(market.add(Market.What.OPEN, symbol, shares));
    }

    void cancel(String symbol, long shares) {
        look(market.add(Market.What.OPEN, symbol, -shares));
    }

    void fill(String symbol, String side, long shares) {
        List<Condition> changed = new ArrayList<>();
        changed.addAll(market.add(Market.What.POSITION, symbol, side.equals("buy") ? shares : -shares));
        changed.addAll(market.add(Market.What.OPEN, symbol, -shares));
        look(changed);
    }

    /** Returns null if the value is unknown or the condition does not exist. */
    Boolean value(String condition) {
        Condition found = conditions.get(condition);
        Condition.Truth value = found == null ? Condition.Truth.UNKNOWN : found.value();
        return value == Condition.Truth.UNKNOWN ? null : value == Condition.Truth.TRUE;
    }

    boolean isArmed(String alert) {
        return alerts.containsKey(alert) && alerts.get(alert).isArmed();
    }

    List<String> fired(int since) {
        return history.since(since);
    }

    /** Ends a step that gave these conditions another value. */
    private void look(List<Condition> changed) {
        for (Alert alert : Changes.carryOn(changed)) {
            if (alert.look()) {
                history.add(alert.name);
            }
        }
    }
}
