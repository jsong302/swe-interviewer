/** One trade between two members, as of its latest version. */
record Trade(String id, String buyer, String seller, String symbol, long qty, long price, int version, Status status) {
    enum Status {
        COUNTS,
        /** May count again later. */
        ON_HOLD,
        /** Never counts again. */
        CANCELLED
    }

    long value() {
        return qty * price;
    }

    boolean counts() {
        return status == Status.COUNTS;
    }

    Trade amended(int newVersion, long newQty, long newPrice) {
        return new Trade(id, buyer, seller, symbol, newQty, newPrice, newVersion, status);
    }

    Trade now(Status newStatus) {
        return new Trade(id, buyer, seller, symbol, qty, price, version, newStatus);
    }
}
