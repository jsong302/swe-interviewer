/** What a condition says. It can be replaced while others keep using the condition. */
interface Form {
    Condition.Truth value();

    /** From now on the owner hears about changes. */
    void attach(Condition owner);

    void detach(Condition owner);

    /** A condition that this one names so many times has another value. */
    default void partChanged(Condition.Truth before, Condition.Truth now, int times) {}
}
