"""The desk: takes requests from clients and messages from the exchange."""

from exposure import Exposure
from fill_log import FillLog
from journal import Journal
from limit_check import LimitCheck
from order import Order, Side, State
from order_store import OrderStore
from positions import Positions
from prices import Prices


class OrderDesk:
    def __init__(self) -> None:
        self._orders = OrderStore()
        self._positions = Positions()
        self._prices = Prices()
        self._exposure = Exposure(self._positions, self._prices)
        self._limits = LimitCheck(self._exposure)
        self._fills = FillLog()
        self._journal = Journal()

    # Settings and market data

    def setLimit(self, client: str, limit: int) -> None:
        self._limits.set(client, limit)

    def price(self, symbol: str, price: int) -> None:
        self._prices.update(symbol, price)

    # Requests from clients

    def submit(self, id: str, client: str, symbol: str, side: str, qty: int) -> str:
        if not self._prices.known(symbol):
            return "NO_PRICE"
        order = Order(id, client, symbol, Side(side), qty)
        if not self._limits.allows(client, symbol, order.side, qty):
            return "OVER_LIMIT"
        self._orders.add(order)
        self._positions.open(client, symbol, order.side, qty)
        self._exposure.changed(client)
        self._journal.write(client, f"SUBMIT {id} {side} {qty} {symbol}")
        return "ACCEPTED"

    def replace(self, id: str, newQty: int) -> str:
        order = self._orders.get(id)
        if order is None or order.state is not State.WORKING:
            return "NOT_WORKING"
        if newQty <= order.filled:
            return "TOO_SMALL"
        old, more = order.qty, newQty - order.qty
        if more > 0:
            if not self._limits.allows(order.client, order.symbol, order.side, more):
                return "OVER_LIMIT"
            self._orders.move_to_back(order)
        order.qty = newQty
        self._positions.open(order.client, order.symbol, order.side, more)
        self._exposure.changed(order.client)
        self._journal.write(order.client, f"REPLACE {id} {old} {newQty}")
        return "ACCEPTED"

    def cancel(self, id: str) -> bool:
        order = self._orders.get(id)
        if order is None or order.state is not State.WORKING:
            return False
        order.state = State.CANCELLING
        self._orders.not_working(order)
        self._journal.write(order.client, f"CANCEL {id}")
        return True

    def cancelAll(self, client: str) -> list[str]:
        ids = self.working(client)
        for id in ids:
            self.cancel(id)
        return ids

    # Messages from the exchange

    def filled(self, id: str, number: int, qty: int) -> bool:
        order = self._orders.get(id)
        if order is None or order.state is State.DONE or not self._fills.is_new(id, number):
            return False
        order.fill(qty)
        if order.state is State.DONE:
            self._orders.not_working(order)
        self._positions.fill(order.client, order.symbol, order.side, qty)
        self._exposure.changed(order.client)
        self._journal.write(order.client, f"FILL {id} {qty}")
        return True

    def cancelled(self, id: str) -> bool:
        order = self._orders.get(id)
        if order is None or order.state is State.DONE:
            return False
        order.state = State.DONE
        self._orders.not_working(order)
        self._positions.open(order.client, order.symbol, order.side, -order.open)
        self._exposure.changed(order.client)
        self._journal.write(order.client, f"CANCELLED {id}")
        return True

    # Questions

    def working(self, client: str) -> list[str]:
        return [order.id for order in self._orders.working(client)]

    def position(self, client: str, symbol: str) -> int:
        return self._positions.get(client, symbol)

    def exposure(self, client: str) -> int:
        return self._exposure.of(client)

    def journal(self, client: str, count: int) -> list[str]:
        return self._journal.latest(client, count)
