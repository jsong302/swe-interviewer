# Strategy launcher

Starts the firm's trading strategies in the morning and brings them back when they die. Each strategy is a separate
process on another machine. The launcher does not run processes itself: it returns the names to start or stop, and
the machines report back when a strategy is ready to trade or has exited.

Everything is in memory and single-threaded. Times are whole milliseconds since midnight and never go backwards from
one call to the next.

## Calls

| Call | Meaning |
|---|---|
| `Launcher(slots, baseDelay, maxDelay, stableAfter, maxCrashes)` | The settings used by the rules below |
| `add(name, needs)` | Adds a strategy that needs the named ones. Returns false, and adds nothing, if the name is taken or a need is unknown. |
| `tick(now)` | Starts what may start now. Returns the names, in the order started. |
| `ready(name, now)` | The strategy reports that it is ready. Returns false if it was not starting. |
| `exited(name, now)` | The strategy's process died. Returns the names told to stop because of it, in the order told. |
| `reset(name)` | An operator clears a failed strategy: its crashes are forgotten and it may start at once. Returns false if it was not failed. |
| `state(name)` | `waiting`, `starting`, `running` or `failed`, or null for an unknown name |
| `journal(since)` | The journal without its first `since` entries |

A strategy is *up* while it is starting or running. A report about a strategy that is unknown or not up is old news,
because the machines answer late. It changes nothing: `ready` returns false and `exited` returns an empty list.

## Files

- `launcher`: the calls above
- `strategy`: one strategy, its state and its counters
- `registry`: all strategies, in the order they were added
- `planner`: chooses what to start
- `slots`: counts the strategies that are starting
- `shutdown`: stops strategies that have lost something they need
- `restarts`: what a crash means for the next start
- `journal`: the record of what was sent

## Rules

1. **Needs first.** A strategy may be up only while everything it needs is running. When one goes down, every strategy
   that is up and relies on it, directly or through others, is told to stop and goes back to waiting.
2. **Order.** Starts go to the earliest added first. Stops go to the latest added first, so nothing is still up when
   something it needs is told to stop.
3. **Slots.** Starting is hard on the machines. At most `slots` strategies are starting at any moment, and a tick starts
   as many as the other rules allow.
4. **Crashes.** Only a strategy's own exit is a crash, whether it was starting or running. Being told to stop is not a
   crash. It changes neither the crash count nor the time of the next allowed start.
5. **Delays.** After the n-th crash in a row, a strategy may start again `baseDelay * 2^(n-1)` ms after that crash, or
   `maxDelay` ms if that is less. At the `maxCrashes`-th crash in a row it is failed instead, and stays down until it is
   reset. If the run that crashed had been ready for `stableAfter` ms or longer, that crash is the first of a new row.
   Nothing else ends a row except a reset.
6. **Journal.** Every start and stop is written once, in the order sent, as `"<time> START <name>"` or
   `"<time> STOP <name>"`. The night team rebuilds the day from it.
