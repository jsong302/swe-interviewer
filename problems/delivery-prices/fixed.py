import logging
from dataclasses import dataclass

log = logging.getLogger(__name__)


class StoreDown(Exception):
    pass


@dataclass(frozen=True)
class Notice:
    id: str
    order: str
    cents: int


class PaymentNotices:
    def __init__(self, store):
        self.store = store

    def handle(self, notice):
        if not self.store.has_order(notice.order):
            log.warning("notice %s: no order %s yet", notice.id, notice.order)
            return 503  # the card company sends it again
        receipt = f"Order {notice.order}: we received {notice.cents} cents."
        self.store.record(notice, receipt)
        return 200


class Store:
    def __init__(self):
        self.down = False
        self.paid = {}  # order -> cents
        self.notices = set()  # a table whose key is the id of the notice
        self.receipts = []  # (order, text), sent by a separate job

    def has_order(self, order):
        self._check()
        return order in self.paid

    def record(self, notice, receipt):
        """One transaction: the notice, the payment and the receipt, or nothing if the notice is there already."""
        self._check()
        if notice.id in self.notices:
            return
        self.notices.add(notice.id)
        self.paid[notice.order] += notice.cents
        self.receipts.append((notice.order, receipt))

    def _check(self):
        if self.down:
            raise StoreDown


class Harness:
    def __init__(self, copies):
        self.store = Store()
        self.copies = [PaymentNotices(self.store) for _ in range(copies)]

    def order(self, id):
        self.store.paid[id] = 0

    def storeDown(self, down):
        self.store.down = down

    def notice(self, copy, id, order, cents):
        """Whether the card company takes the notice as delivered."""
        try:
            return self.copies[copy].handle(Notice(id, order, cents)) == 200
        except StoreDown:
            return False

    def paid(self, order):
        return self.store.paid[order]
