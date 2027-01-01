"""Keeps only texts and numbers. Works out every condition from its text, as 0 for false, 1 for unknown and 2 for true."""


class AlertDesk:
    def __init__(self):
        self.texts = []  # (name, text), in the order added
        self.alerts = []  # [name, when, again, armed]
        self.numbers = {"price": {}, "position": {}, "open": {}}
        self.names = []  # fired so far

    def place(self, name):
        return next((n for n, (known, _) in enumerate(self.texts) if known == name), None)

    def usable(self, text, place):
        """Whether a condition at this place in the list may have the text"""
        kind, *parts = text.split()
        if kind in self.numbers:
            return True
        return set(parts) <= {name for name, _ in self.texts[:place]}

    def addCondition(self, name, text):
        if self.place(name) is not None or not self.usable(text, len(self.texts)):
            return False
        self.texts.append((name, text))
        return True

    def change(self, condition, text):
        place = self.place(condition)
        if place is None or not self.usable(text, place):
            return False
        self.texts[place] = (condition, text)
        self.step()
        return True

    def addAlert(self, name, when, again):
        if name in [alert[0] for alert in self.alerts] or self.place(when) is None or self.place(again) is None:
            return False
        self.alerts.append([name, when, again, self.all_values()[when] != 2])
        return True

    def all_values(self):
        values = {}
        for name, text in self.texts:
            kind, *rest = text.split()
            if kind == "all":
                values[name] = min(values[part] for part in rest)
            elif kind == "any":
                values[name] = max(values[part] for part in rest)
            elif kind == "not":
                values[name] = 2 - values[rest[0]]
            else:
                symbol, direction, limit = rest
                number = self.numbers[kind].get(symbol)
                if number is None:
                    values[name] = 1 if kind == "price" else 2 * (0 > int(limit) if direction == "above" else 0 < int(limit))
                else:
                    values[name] = 2 * (number > int(limit) if direction == "above" else number < int(limit))
        return values

    def step(self):
        values = self.all_values()
        for alert in self.alerts:
            name, when, again, armed = alert
            if armed and values[when] == 2:
                self.names.append(name)
                alert[3] = False
            elif not armed and values[again] == 2 and values[when] != 2:
                alert[3] = True

    def price(self, symbol, price):
        self.numbers["price"][symbol] = price
        self.step()

    def noPrice(self, symbol):
        self.numbers["price"][symbol] = None
        self.step()

    def order(self, symbol, shares):
        self.numbers["open"][symbol] = self.numbers["open"].get(symbol, 0) + shares
        self.step()

    def cancel(self, symbol, shares):
        self.order(symbol, -shares)

    def fill(self, symbol, side, shares):
        position = self.numbers["position"]
        position[symbol] = position.get(symbol, 0) + (shares if side == "buy" else -shares)
        self.order(symbol, -shares)

    def value(self, condition):
        return [False, None, True][self.all_values().get(condition, 1)]

    def isArmed(self, alert):
        return any(name == alert and armed for name, _, _, armed in self.alerts)

    def fired(self, since):
        return self.names[since:]
