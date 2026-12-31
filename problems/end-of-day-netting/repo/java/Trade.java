/** One trade between two members, as of its latest version. */
record Trade(String id, String buyer, String seller, String symbol, long qty, long price, int version) {
    long value() {
        return qty * price;
    }

    Trade amended(int newVersion, long newQty, long newPrice) {
        return new Trade(id, buyer, seller, symbol, newQty, newPrice, newVersion);
    }

    /** The trade that takes this one back. */
    Trade opposite() {
        return new Trade(id, buyer, seller, symbol, -qty, price, version);
    }
}
