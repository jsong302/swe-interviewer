/**
 * What the vendor says a field is from a moment on. A null value means no value of its own.
 *
 * <p>{@code version} is the version of the catalog that this message made. A withdrawal is kept as a fact too: its
 * revision still has to turn away older messages.
 */
record Fact(long time, String value, int revision, int version, boolean withdrawn) {}
