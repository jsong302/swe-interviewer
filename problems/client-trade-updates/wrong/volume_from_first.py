# stage: 1
class Update:
    """What happened in one symbol since a client was last told about it."""

    def __init__(self, symbol, price, venue, qty):
        self.symbol = symbol
        self.last = price
        self.volume = qty
        self.venues = {venue: qty}

    def add(self, price, venue, qty):
        self.last = price
        self.volume += qty
        self.venues[venue] = self.venues.get(venue, 0) + qty

    def row(self):
        return [self.symbol, self.last, self.volume, dict(self.venues)]


class Client:
    def __init__(self):
        self.symbols = set()
        self.waiting = {}  # symbol -> Update, in the order they started waiting


class TradeFeed:
    def __init__(self):
        self.clients = {}

    def subscribe(self, name, symbol):
        client = self.clients.setdefault(name, Client())
        client.symbols.add(symbol)

    def unsubscribe(self, name, symbol):
        client = self.clients.get(name)
        if client is not None:
            client.symbols.discard(symbol)
            client.waiting.pop(symbol, None)

    def onTrade(self, symbol, price, venue, qty):
        update = Update(symbol, price, venue, qty)
        for client in self.clients.values():
            if symbol not in client.symbols:
                continue
            waiting = client.waiting.get(symbol)
            if waiting is None:
                client.waiting[symbol] = update
            elif waiting.last != price or venue not in waiting.venues:
                waiting.add(price, venue, qty)

    def poll(self, name, limit):
        client = self.clients.get(name)
        if client is None:
            return []
        ready = list(client.waiting)[:limit]
        return [client.waiting.pop(symbol).row() for symbol in ready]
