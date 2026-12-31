/** What an exchange sends on a channel. */
sealed interface Message permits LevelUpdate, Message.Clear {
    long number();

    /** Every order of the channel is gone. */
    record Clear(long number) implements Message {}
}
