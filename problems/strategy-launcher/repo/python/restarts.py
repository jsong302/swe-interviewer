from strategy import State, Strategy


class Restarts:
    """Decides when a crashed strategy may start again, and when to give up on it."""

    def __init__(self, base_delay: int, max_delay: int, stable_after: int, max_crashes: int) -> None:
        self._base_delay = base_delay
        self._max_delay = max_delay
        self._stable_after = stable_after
        self._max_crashes = max_crashes

    def crashed(self, strategy: Strategy, now: int) -> None:
        if strategy.ready_at is not None and now - strategy.ready_at >= self._stable_after:
            strategy.crashes = 0
        strategy.crashes += 1
        if strategy.crashes >= self._max_crashes:
            strategy.state = State.FAILED
        else:
            strategy.state = State.WAITING
            strategy.retry_at = now + self._delay(strategy.crashes)

    def forgive(self, strategy: Strategy) -> None:
        strategy.crashes = 0
        strategy.retry_at = 0
        strategy.state = State.WAITING

    def _delay(self, crashes: int) -> int:
        return min(self._max_delay, self._base_delay * 2 ** (crashes - 1))
