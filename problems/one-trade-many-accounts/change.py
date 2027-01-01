import logging
from collections import namedtuple
from contextlib import contextmanager

log = logging.getLogger("split")
log.disabled = True

Trade = namedtuple("Trade", "id qty time")


class DbError(Exception):
    pass


class BankError(Exception):
    pass


def split(qty, sizes):
    """Shares out qty units by size. Units left over go one by one to the largest remainders."""
    total = sum(size for _, size in sizes)
    units = [qty * size // total for _, size in sizes]
    order = sorted(range(len(sizes)), key=lambda i: -(qty * sizes[i][1] % total))
    for i in order[: qty - sum(units)]:
        units[i] += 1
    return [(account, n) for (account, _), n in zip(sizes, units)]


class SplitJob:
    def __init__(self, db, bank):
        self.db = db
        self.bank = bank

    def run(self, trade):
        saved = self.db.shares(trade.id)
        if saved and sum(units for _, units in saved) == trade.qty:
            log.info("trade %s is already split", trade.id)
            return
        shares = split(trade.qty, self.db.account_sizes())
        self.db.delete_shares(trade.id)
        for account, units in shares:
            self.db.insert_share(trade.id, account, units)
        self.bank.send(trade.id, shares)


# Everything below only drives the job with a pretend database and bank.
class PretendDb:
    def __init__(self, accounts, sizes):
        self.now = 0
        self.sizes = [(0, dict(zip(accounts, sizes)))]  # (from when, account -> size)
        self.rows = {}
        self.fail_after = None
        self.turned = False

    def account_sizes(self, at=None):
        known = [sizes for since, sizes in self.sizes if at is None or since <= at][-1]
        rows = list(known.items())
        return rows[::-1] if self.turned else rows

    def shares(self, trade_id):
        return list(self.rows.get(trade_id, []))

    def delete_shares(self, trade_id):
        self.rows.pop(trade_id, None)

    def insert_share(self, trade_id, account, units):
        if self.fail_after is not None:
            self.fail_after -= 1
            if self.fail_after < 0:
                self.fail_after = None
                raise DbError("connection lost")
        self.rows.setdefault(trade_id, []).append((account, units))

    @contextmanager
    def transaction(self):
        before = {trade_id: list(rows) for trade_id, rows in self.rows.items()}
        try:
            yield
        except DbError:
            self.rows = before
            raise


class PretendBank:
    def __init__(self):
        self.known, self.failures = {}, 0

    def send(self, trade_id, shares):
        if self.failures:
            self.failures -= 1
            raise BankError("no answer")
        self.known[trade_id] = list(shares)


class SplitScript:
    def __init__(self, accounts, sizes):
        self.accounts = accounts
        self.db, self.bank = PretendDb(accounts, sizes), PretendBank()
        self.job = SplitJob(self.db, self.bank)
        self.times = {}
        self.first = {}  # (trade, quantity) -> what was saved the first time

    def run(self, trade_id, qty):
        self.db.now += 1
        time = self.times.setdefault(trade_id, self.db.now)
        try:
            self.job.run(Trade(trade_id, qty, time))
            self.first.setdefault((trade_id, qty), self.saved(trade_id))
            return "ok"
        except (DbError, BankError):
            return "failed"

    def resize(self, account, size):
        self.db.now += 1
        self.db.sizes.append((self.db.now, self.db.sizes[-1][1] | {account: size}))

    def turnRows(self):
        self.db.turned = not self.db.turned

    def loseDbAfter(self, inserts):
        self.db.fail_after = inserts

    def loseBank(self, times):
        self.bank.failures = times

    def saved(self, trade_id):
        return self._listed(self.db.shares(trade_id))

    def sameAsFirst(self, trade_id, qty):
        return self.saved(trade_id) == self.first[trade_id, qty]

    def atBank(self, trade_id):
        return self._listed(self.bank.known.get(trade_id, []))

    def _listed(self, shares):
        return [units for name in self.accounts for account, units in shares if account == name]
