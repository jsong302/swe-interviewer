"""Keeps only the list of accepted changes and replays it for every question."""


class Catalog:
    def __init__(self):
        self.changes = []

    def world(self, version):
        """The items at a version: id -> [order, parent, start, end, {field: {time: (revision, kind, value)}}]"""
        items = {}
        for change in self.changes[:version]:
            kind, id = change[:2]
            if kind == "add":
                items[id] = [len(items), change[2], change[3], None, {}]
            elif kind == "end":
                items[id][3] = change[2]
            else:
                field, time, value, revision = change[2:]
                items[id][4].setdefault(field, {})[time] = (revision, kind, value)
        return items

    def now(self):
        return self.world(len(self.changes))

    def add(self, id, parent, start):
        items = self.now()
        if id in items or (parent is not None and parent not in items):
            return False
        self.changes.append(("add", id, parent, start))
        return True

    def end(self, id, time):
        if id not in self.now():
            return False
        self.changes.append(("end", id, time))
        return True

    def message(self, kind, id, field, time, value, revision):
        items = self.now()
        if id not in items or items[id][4].get(field, {}).get(time, (float("-inf"),))[0] >= revision:
            return False
        self.changes.append((kind, id, field, time, value, revision))
        return True

    def load(self, id, field, time, value, revision):
        return self.message("load", id, field, time, value, revision)

    def withdraw(self, id, field, time, revision):
        return self.message("withdraw", id, field, time, None, revision)

    def version(self):
        return len(self.changes)

    @staticmethod
    def exists(item, time):
        return item[2] <= time and (item[3] is None or time < item[3])

    @staticmethod
    def own(item, field, time):
        """(time, value) of the record in force, walking back minute by minute; (None, None) if there is none"""
        records = item[4].get(field, {})
        while time >= 0:
            if time in records and records[time][1] == "load":
                return time, records[time][2]
            time -= 1
        return None, None

    def answer(self, items, id, field, time):
        if id not in items or not self.exists(items[id], time):
            return None
        chain = [id]
        while field != "symbol" and items[chain[-1]][1] is not None:
            chain.append(items[chain[-1]][1])
        values = [self.own(items[i], field, time)[1] for i in chain]
        return next((v for v in values if v is not None), None)

    def value(self, id, field, time):
        return self.answer(self.now(), id, field, time)

    def valueAtVersion(self, id, field, time, version):
        return self.answer(self.world(version), id, field, time)

    def facts(self, id, time):
        items = self.now()
        fields = {f for item in items.values() for f in item[4]}
        found = {f: self.answer(items, id, f, time) for f in fields}
        return {f: v for f, v in found.items() if v is not None}

    def find(self, symbol, time):
        users = []
        for id, item in self.now().items():
            since, value = self.own(item, "symbol", time)
            if value == symbol and self.exists(item, time):
                users.append((-since, item[0], id))
        return min(users)[2] if users else None
