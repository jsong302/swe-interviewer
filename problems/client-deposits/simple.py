"""Keeps every payment and every trade, and works everything out from them again after each step."""


class MarginDesk:
    def __init__(self, extra):
        self.extra = extra
        self.products = {}  # name -> (rate, spread)
        self.contracts = {}  # name -> [product, latest price, still traded]
        self.payments = {}  # client -> amounts, clients in the order added
        self.trades = []  # (client, contract, lots, price)
        self.lines = []  # the journal, which also says which calls are open

    def addProduct(self, product, rate, spread):
        if product in self.products:
            return False
        self.products[product] = (rate, spread)
        return True

    def addContract(self, contract, product, price):
        if contract in self.contracts or product not in self.products:
            return False
        self.contracts[contract] = [product, price, True]
        return True

    def addClient(self, client):
        if client in self.payments:
            return False
        self.payments[client] = []
        return True

    def worth(self, client):
        total = 0
        for amount in self.payments[client]:
            total += amount
        for who, contract, lots, price in self.trades:
            if who == client:
                total += lots * (self.contracts[contract][1] - price)
        return total

    def need(self, client):
        total = 0
        for product, (rate, spread) in self.products.items():
            held = {}
            for who, contract, lots, _ in self.trades:
                if who == client and self.contracts[contract][0] == product and self.contracts[contract][2]:
                    held[contract] = held.get(contract, 0) + lots
            bought = sum(lots for lots in held.values() if lots > 0)
            sold = sum(-lots for lots in held.values() if lots < 0)
            while bought and sold:
                bought -= 1
                sold -= 1
                total += spread
            total += rate * (bought + sold)
        return total

    def target(self, client):
        need = self.need(client)
        part = 0
        while 100 * part < need * self.extra:
            part += max(1, (need * self.extra - 100 * part) // 200)
        return need + part

    def waiting(self):
        """Clients with an open call, read from the journal."""
        names = []
        for line in self.lines:
            kind, name = line.split()[:2]
            if kind == "CALL":
                names.append(name)
            else:
                names.remove(name)
        return names

    def step(self):
        for client in self.payments:
            worth, target = self.worth(client), self.target(client)
            if client in self.waiting():
                if worth >= target:
                    self.lines.append(f"MET {client}")
            elif worth < self.need(client):
                self.lines.append(f"CALL {client} {target - worth}")
        return True

    def deposit(self, client, amount):
        if client not in self.payments:
            return False
        self.payments[client].append(amount)
        return self.step()

    def withdraw(self, client, amount):
        if client not in self.payments or self.worth(client) - amount < self.target(client):
            return False
        self.payments[client].append(-amount)
        return self.step()

    def trade(self, client, contract, lots, price):
        if client not in self.payments or contract not in self.contracts or not self.contracts[contract][2]:
            return False
        self.trades.append((client, contract, lots, price))
        return self.step()

    def price(self, contract, price):
        if contract not in self.contracts or not self.contracts[contract][2]:
            return False
        self.contracts[contract][1] = price
        return self.step()

    def expire(self, contract, price):
        if contract not in self.contracts or not self.contracts[contract][2]:
            return False
        self.contracts[contract][1:] = [price, False]
        return self.step()

    def status(self, client):
        if client not in self.payments:
            return [0, 0, 0]
        worth = self.worth(client)
        return [worth, self.need(client), self.target(client) - worth if client in self.waiting() else 0]

    def openCalls(self, count):
        return [f"{client} {self.target(client) - self.worth(client)}" for client in self.waiting()[:count]]

    def journal(self, since):
        return self.lines[since:]
