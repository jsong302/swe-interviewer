class StoreDown(Exception):
    pass


class VolumeStore:
    """A database table with one row for each symbol, day and minute with trades."""

    def __init__(self, rows):
        self.down = False
        self.rows = {(symbol, day, minute): volume for symbol, day, minute, volume in rows}

    def save(self, symbol, day, minute, volume):
        self._check()
        self.rows[symbol, day, minute] = volume

    def volumes(self, symbol, minute, first_day, last_day):
        self._check()
        found = (self.rows.get((symbol, day, minute)) for day in range(first_day, last_day + 1))
        return [volume for volume in found if volume is not None]

    def _check(self):
        if self.down:
            raise StoreDown


class VolumeAlert:
    """Tells whether a symbol traded unusually much in the minute that just ended."""

    DAYS = 20

    def __init__(self, store, limit, factor):
        self.store = store
        self.limit = limit
        self.factor = factor

    def on_minute(self, symbol, day, minute, volume):
        self.store.save(symbol, day, minute, volume)
        past = self.store.volumes(symbol, minute, day - self.DAYS, day)
        if not past:
            return volume > self.limit
        # volume > factor * average, without rounding
        return volume * len(past) > self.factor * sum(past)


class Harness:
    def __init__(self, limit, factor, rows, today, down):
        self.store = VolumeStore(rows)
        self.alert = VolumeAlert(self.store, limit, factor)
        self.today = today
        self.store.down = down

    def storeDown(self, down):
        self.store.down = down

    def minute(self, symbol, minute, volume):
        """Whether an alert went out."""
        try:
            return self.alert.on_minute(symbol, self.today, minute, volume)
        except StoreDown:
            return False
