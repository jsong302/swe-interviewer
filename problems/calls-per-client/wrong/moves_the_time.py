# stage: 1
class Client:
    def __init__(self, left, since):
        self.left = left  # calls this client may still make
        self.since = since  # the time in ms at which left was brought up to date


class CallLimiter:
    """Lets each client make a number of calls per second, and short bursts on top of that."""

    def __init__(self, per_second, burst):
        self.per_second = per_second
        self.burst = burst
        self.clients = {}

    def allow(self, name, now):
        client = self.clients.get(name)
        if client is None:
            client = self.clients[name] = Client(self.burst, now)
        self._refresh(client, now)
        if client.left < 1:
            return False
        client.left -= 1
        return True

    def waitMs(self, name, now):
        """How long this client has to wait until a call is allowed."""
        client = self.clients.get(name)
        if client is None:
            return 0
        self._refresh(client, now)
        if client.left >= 1:
            return 0
        per_call = -(-1000 // self.per_second)  # ms, rounded up
        return client.since + per_call - now

    def tidy(self, now):
        """Forgets clients with a full allowance, and returns how many are left."""
        for client in self.clients.values():
            self._refresh(client, now)
        self.clients = {name: client for name, client in self.clients.items() if client.left < self.burst}
        return len(self.clients)

    def _refresh(self, client, now):
        added = (now - client.since) * self.per_second // 1000
        if added > 0 or client.left == self.burst:
            client.left = min(self.burst, client.left + added)
            client.since += added * 1000 // self.per_second
