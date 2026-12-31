import threading


class ServiceDown(Exception):
    pass


class Entry:
    def __init__(self, instrument, reload_at):
        self.instrument = instrument  # None: the service does not know the symbol
        self.reload_at = reload_at


class InstrumentCache:
    RETRY_MS = 1_000

    def __init__(self, service, clock, max_age_ms=60_000):
        self.service = service
        self.clock = clock
        self.max_age_ms = max_age_ms
        self.entries = {}
        self.loading = {}  # one lock per symbol
        self.lock = threading.Lock()  # guards the two maps, never held during a load

    def get(self, symbol):
        entry = self._fresh(symbol)
        if entry is not None:
            return entry.instrument
        with self.lock:
            symbol_lock = self.loading.setdefault(symbol, threading.Lock())
        with symbol_lock:
            entry = self._fresh(symbol)  # another thread may have just loaded it
            return entry.instrument if entry is not None else self._load(symbol)

    def _fresh(self, symbol):
        with self.lock:
            entry = self.entries.get(symbol)
        return entry if entry is not None and self.clock() < entry.reload_at else None

    def _load(self, symbol):
        now = self.clock()
        try:
            entry = Entry(self.service.load(symbol), now + self.max_age_ms)
        except ServiceDown:
            with self.lock:
                last = self.entries.get(symbol)
            if last is None:
                raise
            entry = Entry(last.instrument, now + self.RETRY_MS)
        with self.lock:
            self.entries[symbol] = entry
        return entry.instrument


# Everything below only drives the cache with a pretend service and clock.
class PretendService:
    def __init__(self):
        self.lots, self.down, self.calls = {}, False, 0

    def load(self, symbol):
        self.calls += 1
        if self.down:
            raise ServiceDown()
        return self.lots.get(symbol)


class CacheScript:
    def __init__(self):
        self.now = 0
        self.service = PretendService()
        self.cache = InstrumentCache(self.service, lambda: self.now)

    def publish(self, symbol, lot):
        self.service.lots[symbol] = lot

    def setDown(self, down):
        self.service.down = down

    def setTime(self, now):
        self.now = now

    def get(self, symbol):
        try:
            return self.cache.get(symbol)
        except ServiceDown:
            return "service down"

    def serviceCalls(self):
        return self.service.calls
