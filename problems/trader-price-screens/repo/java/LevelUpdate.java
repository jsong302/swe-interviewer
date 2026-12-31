/** The message that an exchange sends when the size at one price has changed. */
record LevelUpdate(long number, Side side, long price, long size) {
    // The size is the new total at this price, 0 when nothing is left.

    enum Side { BID, ASK }
}
