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

    def totals(self, first_day, last_day):
        """One query: the volume of each symbol and minute, added up over these days."""
        self._check()
        totals = {}
        for (symbol, day, minute), volume in self.rows.items():
            if first_day <= day <= last_day:
                totals[symbol, minute] = totals.get((symbol, minute), 0) + volume
        return totals

    def _check(self):
        if self.down:
            raise StoreDown


class SaveQueue:
    """In the service another thread empties it into the store, and keeps a row until it is saved."""

    def __init__(self):
        self.rows = []

    def put(self, *row):
        self.rows.append(row)


class VolumeAlert:
    """Tells whether a symbol traded unusually much in the minute that just ended."""

    DAYS = 20

    def __init__(self, store, queue, limit, factor):
        self.store = store
        self.queue = queue
        self.limit = limit
        self.factor = factor
        self.totals = {}  # (symbol, minute) -> volume of the last DAYS days together

    def load(self, day):
        """Whether the totals for this day are loaded. The thread that saves the rows calls this before trading starts,
        after the last rows of the day before, and then every 30 seconds until it returns True."""
        try:
            self.totals = self.store.totals(day - self.DAYS, day - 1)
            return True
        except StoreDown:
            self.totals = {}  # the fixed limit decides until a load works
            return False

    def on_minute(self, symbol, day, minute, volume):
        self.queue.put(symbol, day, minute, volume)
        total = self.totals.get((symbol, minute), 0)
        if total == 0:
            return volume > self.limit
        # volume > factor * average, without rounding. A day without trades counts as 0.
        return volume * self.DAYS > self.factor * total


class Harness:
    def __init__(self, limit, factor, rows, today, down):
        self.store = VolumeStore(rows)
        self.alert = VolumeAlert(self.store, SaveQueue(), limit, factor)
        self.today = today
        self.loaded = False
        self.storeDown(down)

    def storeDown(self, down):
        self.store.down = down
        self.loaded = self.loaded or self.alert.load(self.today)

    def minute(self, symbol, minute, volume):
        """Whether an alert went out."""
        return self.alert.on_minute(symbol, self.today, minute, volume)
