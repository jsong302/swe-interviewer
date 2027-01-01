import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Follows one trading desk and records the alerts that fire. */
class AlertDesk {
    private final Market market = new Market();
    private final Map<String, Condition> conditions = new HashMap<>();
    private final Reader reader = new Reader(market, conditions);
    private final Map<String, Alert> alerts = new LinkedHashMap<>();
    private final History history = new History();

    boolean addCondition(String name, String text) {
        Condition condition = reader.read(text);
        return condition != null && conditions.putIfAbsent(name, condition) == null;
    }

    boolean addAlert(String name, String when, String again) {
        if (alerts.containsKey(name) || !conditions.containsKey(when) || !conditions.containsKey(again)) {
            return false;
        }
        alerts.put(name, new Alert(name, conditions.get(when), conditions.get(again)));
        return true;
    }

    void price(String symbol, long price) {
        market.set(Market.What.PRICE, symbol, price);
        look();
    }

    void noPrice(String symbol) {
        market.forget(Market.What.PRICE, symbol);
        look();
    }

    void order(String symbol, long shares) {
        add(Market.What.OPEN, symbol, shares);
    }

    void cancel(String symbol, long shares) {
        add(Market.What.OPEN, symbol, -shares);
    }

    void fill(String symbol, String side, long shares) {
        add(Market.What.POSITION, symbol, side.equals("buy") ? shares : -shares);
        add(Market.What.OPEN, symbol, -shares);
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

    private void add(Market.What what, String symbol, long shares) {
        market.set(what, symbol, market.number(what, symbol) + shares);
        look();
    }

    private void look() {
        for (Alert alert : alerts.values()) {
            if (alert.look()) {
                history.add(alert.name);
            }
        }
    }
}
