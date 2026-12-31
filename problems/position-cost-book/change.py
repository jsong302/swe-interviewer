import threading


class ServiceDown(Exception):
    pass


class Entry:
    def __init__(self, instrument, used_at):
        self.instrument = instrument
        self.used_at = used_at


class InstrumentCache:
    def __init__(self, service, clock, max_age_ms=60_000):
        self.service = service
        self.clock = clock
        self.max_age_ms = max_age_ms
        self.entries = {}
        self.lock = threading.Lock()

    def get(self, symbol):
        with self.lock:
            now = self.clock()
            entry = self.entries.get(symbol)
            if entry is not None:
                if now - entry.used_at < self.max_age_ms:
                    entry.used_at = now
                    return entry.instrument
                del self.entries[symbol]
            instrument = self.service.load(symbol)
            if instrument is not None:
                self.entries[symbol] = Entry(instrument, now)
            return instrument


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
