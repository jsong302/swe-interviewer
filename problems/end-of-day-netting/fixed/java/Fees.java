/** What the clearing house charges. */
final class Fees {
    private static final long VALUE_PER_CENT = 100_00;  // one cent for every 100 dollars

    private Fees() {}

    /** The fee that each side pays for a trade of this value. A part of 100 dollars costs a full cent. */
    static long fee(long value) {
        return (value + VALUE_PER_CENT - 1) / VALUE_PER_CENT;
    }
}
