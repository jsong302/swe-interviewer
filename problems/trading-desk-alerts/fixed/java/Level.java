/** Compares a number of the market with a limit. */
class Level implements Form {
    private final Ladder ladder;
    private final boolean above;
    private final long step;

    Level(Ladder ladder, boolean above, long limit) {
        this.ladder = ladder;
        this.above = above;
        step = above ? limit + 1 : limit;
    }

    @Override
    public Condition.Truth value() {
        Long number = ladder.number();
        return number == null ? Condition.Truth.UNKNOWN : Condition.Truth.of((number >= step) == above);
    }

    @Override
    public void attach(Condition owner) {
        ladder.add(step, owner);
    }

    @Override
    public void detach(Condition owner) {
        ladder.remove(step, owner);
    }
}
