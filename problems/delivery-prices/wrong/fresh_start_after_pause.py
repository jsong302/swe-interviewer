# stage: 1
class Unavailable(Exception):
    """The service was not reached, or did not answer."""


class PriceClient:
    """Asks the delivery service for prices. Tries again after a failure, and leaves the service alone while it is down."""

    def __init__(self, service, clock, attempts, first_wait, max_failures, pause):
        self.service = service
        self.clock = clock
        self.attempts = attempts
        self.first_wait = first_wait
        self.max_failures = max_failures
        self.pause = pause
        self.failures = 0  # in a row
        self.rest_until = 0

    def price(self, grams):
        """The price in cents, -1 if the parcel is too heavy, or None if there was no answer."""
        wait = self.first_wait
        for attempt in range(self.attempts):
            if attempt > 0:
                self.clock.sleep(wait)
                wait *= 2
            try:
                answer = self._ask(grams)
            except Unavailable:
                self._failed()
            else:
                self.failures = 0
                return answer
        return None

    def _ask(self, grams):
        if self.clock.now < self.rest_until:
            raise Unavailable
        if self.rest_until:
            self.rest_until = self.failures = 0
        return self.service.price(grams)

    def _failed(self):
        if self.clock.now < self.rest_until:
            return
        self.failures += 1
        if self.failures >= self.max_failures:
            self.rest_until = self.clock.now + self.pause


class Clock:
    def __init__(self):
        self.now = 0

    def sleep(self, ms):
        self.now += ms


class DeliveryService:
    def __init__(self, clock, outages):
        self.clock = clock
        self.outages = outages
        self.asked = []

    def price(self, grams):
        now = self.clock.now
        self.asked.append(now)
        if any(start <= now < end for start, end in self.outages):
            raise Unavailable
        return 300 + grams // 10 if grams <= 20_000 else -1


class Shop:
    """A test bench: the client with a clock and a service that follow a script."""

    def __init__(self, attempts, first_wait, max_failures, pause, outages):
        self.clock = Clock()
        self.service = DeliveryService(self.clock, outages)
        self.client = PriceClient(self.service, self.clock, attempts, first_wait, max_failures, pause)

    def price(self, at, grams):
        self.clock.now = max(self.clock.now, at)
        return self.client.price(grams)

    def asked(self):
        return list(self.service.asked)
