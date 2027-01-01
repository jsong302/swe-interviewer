# stage: 1
import bisect
from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Advert:
    price: int
    number: int  # 1, 2, 3, ... in the order the adverts were added
    id: str


class AdvertList:
    """The adverts that are online, cheapest first. Those with the same price are in the order they were added."""

    def __init__(self):
        self.adverts = []
        self.by_id = {}
        self.added = 0

    def add(self, id, price):
        if id in self.by_id:
            return False
        self.added += 1
        advert = Advert(price, self.added, id)
        bisect.insort(self.adverts, advert)
        self.by_id[id] = advert
        return True

    def remove(self, id):
        advert = self.by_id.pop(id, None)
        if advert is None:
            return False
        del self.adverts[bisect.bisect_left(self.adverts, advert)]
        return True

    def page(self, cursor, size):
        """Up to `size` adverts after the cursor, and the cursor to send for the page after that."""
        start = self._after(cursor) if cursor else 0
        adverts = self.adverts[start : start + size]
        if adverts:
            cursor = f"{adverts[-1].price}:{adverts[-1].id}"
        return adverts, cursor

    def _after(self, cursor):
        price, id = cursor.split(":")
        place = bisect.bisect_left(self.adverts, int(price), key=lambda advert: advert.price)
        first = place
        while place < len(self.adverts) and self.adverts[place].price == int(price):
            place += 1
            if self.adverts[place - 1].id == id:
                return place
        return first


class Site:
    """A test bench: the list and its readers. Each reader sends back the cursor that came with the page before."""

    def __init__(self):
        self.list = AdvertList()
        self.cursors = {}  # reader -> cursor

    def add(self, id, price):
        return self.list.add(id, price)

    def remove(self, id):
        return self.list.remove(id)

    def nextPage(self, reader, size):
        adverts, self.cursors[reader] = self.list.page(self.cursors.get(reader, ""), size)
        return [advert.id for advert in adverts]
