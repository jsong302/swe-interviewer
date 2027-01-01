CALL = 1000  # one call, in thousandths


class Client:
    def __init__(self, left, since):
        self.left = left  # what this client may still use, in thousandths of a call
        self.since = since  # the time in ms at which left was brought up to date


class CallLimiter:
    """Lets each client make a number of calls per second, and short bursts on top of that."""

    def __init__(self, per_second, burst):
        self.per_second = per_second  # also the thousandths of a call added in each ms
        self.burst = burst * CALL
        self.clients = {}

    def allow(self, name, now):
        client = self.clients.get(name)
        if client is None:
            client = self.clients[name] = Client(self.burst, now)
        self._refresh(client, now)
        if client.left < CALL:
            return False
        client.left -= CALL
        return True

    def waitMs(self, name, now):
        """How long this client has to wait until a call is allowed."""
        client = self.clients.get(name)
        if client is None:
            return 0
        self._refresh(client, now)
        if client.left >= CALL:
            return 0
        return -((client.left - CALL) // self.per_second)  # rounded up

    def tidy(self, now):
        """Forgets clients with a full allowance, and returns how many are left."""
        for client in self.clients.values():
            self._refresh(client, now)
        self.clients = {name: client for name, client in self.clients.items() if client.left < self.burst}
        return len(self.clients)

    def _refresh(self, client, now):
        client.left = min(self.burst, client.left + (now - client.since) * self.per_second)
        client.since = now
