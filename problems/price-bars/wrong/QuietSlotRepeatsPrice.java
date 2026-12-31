// stage: 1
class PriceBars {
    private final long slotLength;
    private final long[][] bars;

    PriceBars(long slotLength, int slots) {
        this.slotLength = slotLength;
        bars = new long[slots][];
    }

    void onTrade(long id, long time, long price, long size) {
        int slot = (int) (time / slotLength);
        if (bars[slot] == null) bars[slot] = new long[] {price, price, price, price, 0};
        long[] bar = bars[slot];
        bar[1] = Math.max(bar[1], price);
        bar[2] = Math.min(bar[2], price);
        bar[3] = price;
        bar[4] += size;
    }

    long[] bar(int slot) {
        if (bars[slot] != null) return bars[slot];
        for (int before = slot - 1; before >= 0; before--) {
            if (bars[before] != null) {
                long close = bars[before][3];
                return new long[] {close, close, close, close, 0};
            }
        }
        return new long[0];
    }
}
