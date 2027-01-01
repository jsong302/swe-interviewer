/** Compares a number of the market with a limit. */
class Level implements Condition {
    private final Market market;
    private final Market.What what;
    private final String symbol;
    private final boolean above;
    private final long limit;

    Level(Market market, Market.What what, String symbol, boolean above, long limit) {
        this.market = market;
        this.what = what;
        this.symbol = symbol;
        this.above = above;
        this.limit = limit;
    }

    @Override
    public Truth value() {
        Long number = market.number(what, symbol);
        if (number == null) {
            return Truth.UNKNOWN;
        }
        return Truth.of(above ? number > limit : number < limit);
    }
}
