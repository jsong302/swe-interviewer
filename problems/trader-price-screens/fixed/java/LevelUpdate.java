/** The size at one price has changed. */
record LevelUpdate(long number, Side side, long price, long size) implements Message {
    // The size is the new total at this price, 0 when nothing is left.

    enum Side { BID, ASK }
}
