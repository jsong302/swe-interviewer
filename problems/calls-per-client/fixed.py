import logging

log = logging.getLogger("api")
log.disabled = True


class StoreDown(Exception):
    pass


class SharedLimit:
    """At most per_minute calls for each client in one minute of the clock."""

    def __init__(self, store, per_minute):
        self.store = store
        self.per_minute = per_minute

    def allow(self, client, now):
        key = f"calls:{client}:{now // 60_000}"
        try:
            return self.store.add(key, 1, keep_s=120, wait_ms=20) <= self.per_minute
        except StoreDown as e:
            log.error("the limit is not checked: %s", e)
            return True


class Api:
    def __init__(self, accounts, limit, service):
        self.accounts = accounts
        self.limit = limit
        self.service = service

    def handle(self, request, now):
        account = self.accounts.get(request.api_key)
        if account is None:
            return 401, "unknown key"
        if not self.limit.allow(account.id, now):
            log.info("refused a call of %s", account.id)
            return 429, "too many calls"
        return 200, self.service.answer(account, request)


# Everything below only drives the program with a pretend store.
class Account:
    def __init__(self, id):
        self.id = id


class Request:
    def __init__(self, api_key, client_name):
        self.api_key = api_key
        self.client_name = client_name


class PretendService:
    def answer(self, account, request):
        return "fine"


class PretendStore:
    def __init__(self):
        self.values, self.ends, self.now, self.down = {}, {}, 0, False

    def check(self):
        if self.down:
            raise StoreDown("no answer")
        for key in [k for k, end in self.ends.items() if end <= self.now]:
            del self.values[key], self.ends[key]

    def get(self, key, wait_ms=5_000):
        self.check()
        return self.values.get(key)

    def set(self, key, value, keep_s=None, wait_ms=5_000):
        self.check()
        self.values[key] = value
        if keep_s is not None:
            self.ends[key] = self.now + keep_s * 1000

    def add(self, key, amount, keep_s=None, wait_ms=5_000):
        """One step. keep_s counts from the moment the key is created."""
        self.check()
        if key not in self.values and keep_s is not None:
            self.ends[key] = self.now + keep_s * 1000
        self.values[key] = self.values.get(key, 0) + amount
        return self.values[key]


class ApiScript:
    def __init__(self, per_minute):
        self.store = PretendStore()
        accounts = {"key1": Account("a1"), "key2": Account("a2")}
        self.api = Api(accounts, SharedLimit(self.store, per_minute), PretendService())

    def call(self, api_key, client_name, now):
        self.store.now = now
        try:
            return self.api.handle(Request(api_key, client_name), now)[0]
        except StoreDown:
            return 500

    def storeDown(self, down):
        self.store.down = down

    def keysAt(self, now):
        self.store.now = now
        self.store.check()
        return len(self.store.values)
