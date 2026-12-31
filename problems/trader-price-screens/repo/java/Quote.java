/** What a screen shows for one symbol. A side without orders is null. */
record Quote(String symbol, boolean sure, Level bid, Level ask) {
    record Level(long price, long size) {
        @Override
        public String toString() {
            return size + "@" + price;
        }
    }

    static Quote unsure(String symbol) {
        return new Quote(symbol, false, null, null);
    }

    @Override
    public String toString() {
        if (!sure) {
            return symbol + " UNSURE";
        }
        return symbol + " " + (bid == null ? "-" : bid) + " " + (ask == null ? "-" : ask);
    }
}
