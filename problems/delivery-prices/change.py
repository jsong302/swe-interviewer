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
    def __init__(self, store, mailer):
        self.store = store
        self.mailer = mailer
        self.known = set()

    def handle(self, notice):
        if notice.id in self.known:
            return 200
        self.known.add(notice.id)
        if not self.store.has_order(notice.order):
            log.warning("notice %s: no order %s", notice.id, notice.order)
            return 200
        self.store.add_payment(notice.order, notice.cents)
        receipt = f"Order {notice.order}: we received {notice.cents} cents."
        self.mailer.send(self.store.email(notice.order), receipt)
        return 200


class Store:
    def __init__(self):
        self.down = False
        self.paid = {}  # order -> cents

    def has_order(self, order):
        self._check()
        return order in self.paid

    def add_payment(self, order, cents):
        self._check()
        self.paid[order] += cents

    def email(self, order):
        self._check()
        return f"{order}@shop.example"

    def _check(self):
        if self.down:
            raise StoreDown


class Mailer:
    def send(self, address, text):
        pass


class Harness:
    def __init__(self, copies):
        self.store = Store()
        self.copies = [PaymentNotices(self.store, Mailer()) for _ in range(copies)]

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
