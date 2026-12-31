## Read first

Follow one message: `PriceBoard` receives it, `Channel` judges its number, `Book` applies or keeps it, and `Screens` decides who has to hear about it.

## Task 1

**A wrong price without a warning.** After a gap, only the symbol of the *next* message became unsure. That symbol is just the one that happened to show us the gap. The lost message may have been about any symbol of the channel, so every book of the channel must become unsure, and every screen that watches one of them must hear about it. Marking the books without telling the screens repairs `quote` and leaves the screens wrong.

**A screen that keeps an old price.** `Screens` remembered the last text sent for each symbol, shared by all screens. If one screen has received B and the price returns to B, the symbol stopped waiting for everybody, also for a screen that still shows A. What was sent belongs to the pair of screen and symbol. `unwatch` must forget it. Dropping the comparison also makes the test pass, but then screens receive what they already show.

## Task 2

`clear` is one message about many symbols. It needs every step that an update has:

- its number is judged once for the channel, and it can be the message that reveals a gap;
- an unsure book keeps it, in order, with the updates;
- a snapshot that already includes it wins;
- screens hear about it in the order of the channel.

So make it a second kind of message and send it down the same path. An empty book after `clear` looks certain, but rule 2 says that only a snapshot ends the doubt.

## Task 3

Two costs hide in one update. The first is the search for the best price among thousands. A sorted map answers directly in Java and C++. Python has none, so use a heap that may still hold prices that are gone, and throw those away when they reach the top.

The second is the list of waiting symbols. It needs a quick answer to "is it there", removal from the middle, and the first one out: a `LinkedHashSet`, an `OrderedDict`, or a list with a map of places in C++. A symbol that is waiting already must not be put at the back.

Also keep the watchers of each symbol, and stop early when the text did not change. Most updates are not about the best price.

**Cost.** An update is O(log n) in the prices of one side, plus the screens that watch the symbol. A poll costs only what it returns.

## Out loud

A strong candidate asks "what do we *not* know after a gap?" and says that news is a matter between one screen and one symbol. They mention that kept messages grow if no snapshot comes, and would set an alarm on how long a symbol stays unsure.
